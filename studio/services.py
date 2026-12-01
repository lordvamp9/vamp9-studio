import base64
import io
import time
import qrcode
import requests
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import Disco, HistorialOperacion, PedidoDisco, ReservaSesion

_CACHE_INDICADORES = {"timestamp": 0, "data": None}
_CACHE_CLIMA = {}

def registrar_historial(usuario, accion, entidad, referencia_id="", detalle=""):
    user_obj = usuario if (usuario and getattr(usuario, "is_authenticated", False)) else None
    return HistorialOperacion.objects.create(
        usuario=user_obj,
        accion=accion,
        entidad=entidad,
        referencia_id=str(referencia_id),
        detalle=detalle,
    )

def crear_reserva_estudio(reserva, usuario, via_api=False):
    reserva.usuario = usuario
    reserva.full_clean()
    reserva.save()
    accion = HistorialOperacion.ACCION_API if via_api else HistorialOperacion.ACCION_CREAR
    registrar_historial(
        usuario,
        accion,
        "ReservaSesion",
        reserva.codigo_reserva,
        f"Reservó '{reserva.sala.nombre}' para {reserva.fecha:%d/%m/%Y} ({reserva.bloque_horario}) - Total ${reserva.total_clp:,} CLP.",
    )
    return reserva

def cambiar_estado_reserva(reserva, nuevo_estado, usuario):
    permitidos = ReservaSesion.TRANSICIONES_VALIDAS.get(reserva.estado, [])
    if nuevo_estado not in permitidos:
        raise ValidationError(
            f"Transición no permitida: no es posible pasar de '{reserva.get_estado_display()}' a '{nuevo_estado}'."
        )
    estado_anterior_code = reserva.estado
    estado_anterior = reserva.get_estado_display()
    reserva.estado = nuevo_estado
    if estado_anterior_code == ReservaSesion.ESTADO_CANCELADA:
        reserva.full_clean()
    reserva.save(update_fields=["estado", "actualizado_en"])
    registrar_historial(
        usuario,
        HistorialOperacion.ACCION_ESTADO,
        "ReservaSesion",
        reserva.codigo_reserva,
        f"Cambió estado de reserva {reserva.codigo_reserva} de {estado_anterior} a {reserva.get_estado_display()}.",
    )
    return reserva

def crear_pedido_disco(pedido, usuario, via_api=False):
    with transaction.atomic():
        disco = Disco.objects.get(pk=pedido.disco_id)
        pedido.usuario = usuario
        pedido.disco = disco
        pedido.precio_unitario_clp = disco.precio_clp
        pedido.full_clean()

        if pedido.cantidad > disco.stock_disponible:
            raise ValidationError(
                {"cantidad": f"Stock insuficiente: solo quedan {disco.stock_disponible} unidad(es)."}
            )

        disco.stock_disponible -= pedido.cantidad
        disco.save(update_fields=["stock_disponible"])
        pedido.save()

        accion = HistorialOperacion.ACCION_API if via_api else HistorialOperacion.ACCION_CREAR
        registrar_historial(
            usuario,
            accion,
            "PedidoDisco",
            pedido.codigo_pedido,
            f"{pedido.get_tipo_solicitud_display()} de '{disco.titulo}' x{pedido.cantidad} "
            f"(Total ${pedido.total_clp:,} CLP). Stock restante: {disco.stock_disponible}.",
        )
        return pedido

def cambiar_estado_pedido(pedido, nuevo_estado, usuario):
    permitidos = PedidoDisco.TRANSICIONES_VALIDAS.get(pedido.estado, [])
    if nuevo_estado not in permitidos:
        raise ValidationError(
            f"Transición no permitida: no es posible pasar de '{pedido.get_estado_display()}' a '{nuevo_estado}'."
        )
    with transaction.atomic():
        estado_anterior_code = pedido.estado
        estado_anterior = pedido.get_estado_display()
        nota_stock = ""

        if estado_anterior_code == PedidoDisco.ESTADO_CANCELADO and nuevo_estado == PedidoDisco.ESTADO_PENDIENTE:
            disco = Disco.objects.get(pk=pedido.disco_id)
            if pedido.cantidad > disco.stock_disponible:
                raise ValidationError(
                    f"Stock insuficiente para reactivar el pedido: solo quedan {disco.stock_disponible} unidad(es)."
                )
            disco.stock_disponible -= pedido.cantidad
            disco.save(update_fields=["stock_disponible"])
            nota_stock = f" Stock descontado nuevamente (-{pedido.cantidad}, ahora {disco.stock_disponible})."
        elif nuevo_estado == PedidoDisco.ESTADO_CANCELADO:
            disco = Disco.objects.get(pk=pedido.disco_id)
            disco.stock_disponible += pedido.cantidad
            disco.save(update_fields=["stock_disponible"])
            nota_stock = f" Stock restaurado (+{pedido.cantidad}, ahora {disco.stock_disponible})."

        pedido.estado = nuevo_estado
        pedido.save(update_fields=["estado", "actualizado_en"])

        registrar_historial(
            usuario,
            HistorialOperacion.ACCION_ESTADO,
            "PedidoDisco",
            pedido.codigo_pedido,
            f"Cambió estado de pedido {pedido.codigo_pedido} de {estado_anterior} a {pedido.get_estado_display()}.{nota_stock}",
        )
        return pedido

def generar_qr_base64(texto):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=2,
    )
    qr.add_data(texto)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#111827", back_color="#FFFFFF")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"

def obtener_indicadores_chile():
    """Consulta mindicador.cl (API REST pública chilena sin API key) con caché de 15 min y fallback."""
    ahora = time.time()
    if _CACHE_INDICADORES["data"] and (ahora - _CACHE_INDICADORES["timestamp"] < 900):
        return _CACHE_INDICADORES["data"]

    fallback = {
        "dolar": 950.0,
        "uf": 38500.0,
        "fuente": "Valor referencial (offline)",
        "en_vivo": False,
    }
    try:
        resp = requests.get("https://mindicador.cl/api", timeout=3.5)
        resp.raise_for_status()
        payload = resp.json()
        data = {
            "dolar": float(payload.get("dolar", {}).get("valor", 950.0)),
            "uf": float(payload.get("uf", {}).get("valor", 38500.0)),
            "fuente": "mindicador.cl (en vivo)",
            "en_vivo": True,
        }
        _CACHE_INDICADORES["data"] = data
        _CACHE_INDICADORES["timestamp"] = ahora
        return data
    except Exception:
        return fallback

def buscar_itunes(termino, limite=6):
    """Consulta iTunes Search API (gratis, sin API key) para previews de audio 30s y portadas HD."""
    termino = (termino or "").strip()
    if not termino:
        return {"resultados": [], "fuente": "iTunes Search API", "error": None}
    try:
        resp = requests.get(
            "https://itunes.apple.com/search",
            params={
                "term": termino,
                "entity": "song",
                "limit": min(max(int(limite), 1), 12),
                "country": "CL",
            },
            timeout=5,
        )
        resp.raise_for_status()
        items = resp.json().get("results", [])
        resultados = []
        for item in items:
            artwork = item.get("artworkUrl100", "")
            artwork_hd = artwork.replace("100x100bb", "400x400bb") if artwork else ""
            resultados.append(
                {
                    "track": item.get("trackName", ""),
                    "artista": item.get("artistName", ""),
                    "album": item.get("collectionName", ""),
                    "genero": item.get("primaryGenreName", ""),
                    "portada": artwork_hd,
                    "preview_url": item.get("previewUrl", ""),
                    "anio": (item.get("releaseDate") or "")[:4],
                }
            )
        return {"resultados": resultados, "fuente": "iTunes Search API", "error": None}
    except Exception:
        return {
            "resultados": [],
            "fuente": "iTunes Search API",
            "error": "No fue posible conectar con iTunes API en este momento. Puedes ingresar los datos manualmente.",
        }

WEATHER_DESC = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    51: "Llovizna ligera",
    61: "Lluvia moderada",
    63: "Lluvia",
    80: "Chubascos",
    95: "Tormenta",
}

def obtener_clima_ciudad(lat, lon):
    """Consulta Open-Meteo API (gratis, sin API key) con caché por coordenadas."""
    key = (round(float(lat), 2), round(float(lon), 2))
    ahora = time.time()
    cached = _CACHE_CLIMA.get(key)
    if cached and (ahora - cached["ts"] < 1800):
        return cached["data"]
    try:
        resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,weather_code",
                "timezone": "America/Santiago",
            },
            timeout=3,
        )
        resp.raise_for_status()
        current = resp.json().get("current", {})
        code = int(current.get("weather_code", 0))
        data = {
            "temp": current.get("temperature_2m"),
            "descripcion": WEATHER_DESC.get(code, "Clima variable"),
            "en_vivo": True,
        }
        _CACHE_CLIMA[key] = {"ts": ahora, "data": data}
        return data
    except Exception:
        return {"temp": None, "descripcion": "No disponible", "en_vivo": False}

def obtener_preview_deezer_track(track_id):
    """Obtiene una URL fresca de preview MP3 (30s) desde la API pública de Deezer (sin API key)."""
    try:
        resp = requests.get(f"https://api.deezer.com/track/{int(track_id)}", timeout=5)
        resp.raise_for_status()
        return resp.json().get("preview") or ""
    except Exception:
        return ""

