import csv
import io
from datetime import datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, ProtectedError, Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
import openpyxl
from openpyxl.styles import Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from accounts.decorators import obtener_perfil, rol_requerido
from accounts.models import PerfilUsuario
from .forms import (
    DiscoForm,
    EventoShowcaseForm,
    PedidoDiscoForm,
    ReservaSesionForm,
    SalaEstudioForm,
)
from .models import (
    Disco,
    EventoShowcase,
    HistorialOperacion,
    PedidoDisco,
    ReservaSesion,
    SalaEstudio,
)
from .services import (
    cambiar_estado_pedido,
    cambiar_estado_reserva,
    crear_pedido_disco,
    crear_reserva_estudio,
    generar_qr_base64,
    obtener_clima_ciudad,
    obtener_indicadores_chile,
    registrar_historial,
)


def _es_staff_estudio(user):
    perfil = obtener_perfil(user)
    return bool(perfil and perfil.es_staff_estudio)


def _mostrar_errores_validation(request, exc):
    if hasattr(exc, "message_dict"):
        for campo, lista in exc.message_dict.items():
            for msg in lista:
                messages.error(request, f"{msg}")
    else:
        for msg in exc.messages:
            messages.error(request, msg)


# =========================
# 1. LANDING PÚBLICA & DASHBOARD (RF08)
# =========================
def home_view(request):
    discos_propios = Disco.objects.filter(activo=True, artista__iexact="vamp9").order_by("sku")
    discos_curados = Disco.objects.filter(activo=True).exclude(artista__iexact="vamp9").order_by("sku")[:6]
    salas_destacadas = SalaEstudio.objects.filter(estado=SalaEstudio.ESTADO_DISPONIBLE)[:3]
    eventos_proximos = EventoShowcase.objects.select_related("sala", "disco_destacado").filter(
        estado=EventoShowcase.ESTADO_PROGRAMADO
    )[:3]
    indicadores = obtener_indicadores_chile()
    return render(
        request,
        "studio/home.html",
        {
            "discos_propios": discos_propios,
            "discos_curados": discos_curados,
            "salas_destacadas": salas_destacadas,
            "eventos_proximos": eventos_proximos,
            "indicadores": indicadores,
            "total_discos": Disco.objects.filter(activo=True).count(),
            "total_salas": SalaEstudio.objects.count(),
        },
    )


@login_required
def dashboard_view(request):
    perfil = obtener_perfil(request.user)
    es_staff = perfil.es_staff_estudio
    indicadores = obtener_indicadores_chile()

    if es_staff:
        reservas_qs = ReservaSesion.objects.select_related("sala", "usuario")
        pedidos_qs = PedidoDisco.objects.select_related("disco", "usuario")
        actividades = HistorialOperacion.objects.select_related("usuario")[:8]
    else:
        reservas_qs = ReservaSesion.objects.select_related("sala", "usuario").filter(usuario=request.user)
        pedidos_qs = PedidoDisco.objects.select_related("disco", "usuario").filter(usuario=request.user)
        actividades = HistorialOperacion.objects.select_related("usuario").filter(usuario=request.user)[:8]

    ingresos_reservas = (
        reservas_qs.exclude(estado=ReservaSesion.ESTADO_CANCELADA).aggregate(s=Sum("total_clp"))["s"] or 0
    )
    ingresos_pedidos = (
        pedidos_qs.exclude(estado=PedidoDisco.ESTADO_CANCELADO).aggregate(s=Sum("total_clp"))["s"] or 0
    )
    total_ingresos = ingresos_reservas + ingresos_pedidos

    stock_total = Disco.objects.filter(activo=True).aggregate(s=Sum("stock_disponible"))["s"] or 0

    kpis = [
        {
            "titulo": "Discos vamp9 en Catálogo" if es_staff else "Discos Disponibles",
            "valor": Disco.objects.filter(activo=True).count(),
            "subtitulo": f"{stock_total} unidades/cupos disponibles",
            "icono": "bi-vinyl-fill",
            "color": "vamp-accent",
        },
        {
            "titulo": "Reservas de Estudio" if es_staff else "Mis Reservas de Estudio",
            "valor": reservas_qs.exclude(estado=ReservaSesion.ESTADO_CANCELADA).count(),
            "subtitulo": f"{reservas_qs.filter(estado=ReservaSesion.ESTADO_PENDIENTE).count()} pendiente(s)",
            "icono": "bi-mic-fill",
            "color": "vamp-cyan",
        },
        {
            "titulo": "Pedidos / Preventas Discos" if es_staff else "Mis Compras y Reservas",
            "valor": pedidos_qs.exclude(estado=PedidoDisco.ESTADO_CANCELADO).count(),
            "subtitulo": f"{pedidos_qs.filter(tipo_solicitud=PedidoDisco.TIPO_RESERVA).count()} pre-orden(es)",
            "icono": "bi-bag-heart-fill",
            "color": "vamp-gold",
        },
        {
            "titulo": "Ingresos Activos (CLP)" if es_staff else "Total Mis Solicitudes",
            "valor": total_ingresos,
            "es_moneda": True,
            "subtitulo": f"≈ US${total_ingresos / indicadores['dolar']:,.2f} ({indicadores['fuente']})",
            "icono": "bi-cash-stack",
            "color": "vamp-emerald",
        },
    ]

    # Gráfico 1: Pedidos de Discos por Estado
    estado_labels_pedidos = dict(PedidoDisco.ESTADOS)
    pedidos_por_estado_raw = pedidos_qs.values("estado").annotate(total=Count("id"))
    pedidos_map = {row["estado"]: row["total"] for row in pedidos_por_estado_raw}
    chart_pedidos = {
        "labels": [label for _, label in PedidoDisco.ESTADOS],
        "data": [pedidos_map.get(code, 0) for code, _ in PedidoDisco.ESTADOS],
    }

    # Gráfico 2: Reservas por Sala (Staff) o por Estado de Reserva (Cliente)
    if es_staff:
        salas_raw = (
            SalaEstudio.objects.annotate(
                total_res=Count("reservas", filter=~Q(reservas__estado=ReservaSesion.ESTADO_CANCELADA))
            )
            .order_by("-total_res")
        )
        chart_salas = {
            "titulo": "Reservas Activas por Sala de Estudio",
            "labels": [s.nombre.split("—")[0].strip() for s in salas_raw],
            "data": [s.total_res for s in salas_raw],
        }
    else:
        res_raw = reservas_qs.values("estado").annotate(total=Count("id"))
        res_map = {r["estado"]: r["total"] for r in res_raw}
        chart_salas = {
            "titulo": "Mis Sesiones de Estudio por Estado",
            "labels": [label for _, label in ReservaSesion.ESTADOS],
            "data": [res_map.get(code, 0) for code, _ in ReservaSesion.ESTADOS],
        }

    return render(
        request,
        "studio/dashboard.html",
        {
            "perfil": perfil,
            "kpis": kpis,
            "chart_pedidos": chart_pedidos,
            "chart_salas": chart_salas,
            "actividades": actividades,
            "ultimos_pedidos": pedidos_qs[:5],
            "proximas_reservas": reservas_qs.exclude(estado=ReservaSesion.ESTADO_CANCELADA)[:5],
            "indicadores": indicadores,
            "estado_labels_pedidos": estado_labels_pedidos,
        },
    )


# =========================
# 2. DISCOGRAFÍA DE vamp9 (RF03, RF09)
# =========================
@login_required
def disco_lista_view(request):
    q = request.GET.get("q", "").strip()
    formato = request.GET.get("formato", "").strip()
    modalidad = request.GET.get("modalidad", "").strip()
    coleccion = request.GET.get("coleccion", "").strip()
    orden = request.GET.get("orden", "-anio_lanzamiento").strip()

    base_qs = Disco.objects.all()
    if not _es_staff_estudio(request.user):
        base_qs = base_qs.filter(activo=True)

    discos_propios = base_qs.filter(artista__iexact="vamp9").order_by("sku")

    discos = base_qs
    if q:
        discos = discos.filter(
            Q(titulo__icontains=q)
            | Q(sku__icontains=q)
            | Q(genero__icontains=q)
            | Q(artista__icontains=q)
            | Q(track_destacado__icontains=q)
        )
    if formato:
        discos = discos.filter(formato=formato)
    if modalidad == "preventa":
        discos = discos.filter(es_preventa=True)
    elif modalidad == "stock":
        discos = discos.filter(es_preventa=False, stock_disponible__gt=0)
    if coleccion == "vamp9":
        discos = discos.filter(artista__iexact="vamp9")
    elif coleccion == "curado":
        discos = discos.exclude(artista__iexact="vamp9")

    ordenes_validos = {
        "-anio_lanzamiento": ["-anio_lanzamiento", "titulo"],
        "precio_asc": ["precio_clp"],
        "precio_desc": ["-precio_clp"],
        "titulo": ["titulo"],
    }
    discos = discos.order_by(*ordenes_validos.get(orden, ["-anio_lanzamiento", "titulo"]))

    paginator = Paginator(discos, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    mostrar_seccion_propios = (
        not q and not formato and not modalidad and not coleccion and page_obj.number == 1
    )

    return render(
        request,
        "studio/disco_lista.html",
        {
            "page_obj": page_obj,
            "discos_propios": discos_propios,
            "mostrar_seccion_propios": mostrar_seccion_propios,
            "q": q,
            "formato": formato,
            "modalidad": modalidad,
            "coleccion": coleccion,
            "orden": orden,
            "formatos": Disco.FORMATOS,
            "indicadores": obtener_indicadores_chile(),
        },
    )


@login_required
def disco_detalle_view(request, pk):
    disco = get_object_or_404(Disco, pk=pk)
    if not disco.activo and not _es_staff_estudio(request.user):
        raise PermissionDenied("Este disco no está disponible actualmente.")
    eventos = disco.eventos.select_related("sala").all()
    return render(
        request,
        "studio/disco_detalle.html",
        {
            "disco": disco,
            "eventos": eventos,
            "indicadores": obtener_indicadores_chile(),
        },
    )


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def disco_crear_view(request):
    form = DiscoForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        disco = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_CREAR,
            "Disco",
            disco.sku,
            f"Agregó '{disco.titulo}' ({disco.get_formato_display()}) a la discografía de vamp9.",
        )
        messages.success(request, f"Disco '{disco.titulo}' registrado correctamente.")
        return redirect("studio:disco_detalle", pk=disco.pk)
    return render(request, "studio/disco_form.html", {"form": form, "modo": "Nuevo Disco"})


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def disco_editar_view(request, pk):
    disco = get_object_or_404(Disco, pk=pk)
    form = DiscoForm(request.POST or None, instance=disco)
    if request.method == "POST" and form.is_valid():
        disco = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_EDITAR,
            "Disco",
            disco.sku,
            f"Actualizó datos/stock de '{disco.titulo}' (Stock: {disco.stock_disponible}).",
        )
        messages.success(request, f"Disco '{disco.titulo}' actualizado.")
        return redirect("studio:disco_detalle", pk=disco.pk)
    return render(
        request,
        "studio/disco_form.html",
        {"form": form, "disco": disco, "modo": "Editar Disco"},
    )


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def disco_eliminar_view(request, pk):
    disco = get_object_or_404(Disco, pk=pk)
    if request.method == "POST":
        titulo = disco.titulo
        sku = disco.sku
        try:
            disco.delete()
            registrar_historial(
                request.user,
                HistorialOperacion.ACCION_ELIMINAR,
                "Disco",
                sku,
                f"Eliminó el disco '{titulo}' ({sku}) del catálogo.",
            )
            messages.success(request, f"Disco '{titulo}' eliminado correctamente.")
            return redirect("studio:disco_lista")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar '{titulo}' porque tiene pedidos/reservas asociados. Puedes desactivarlo editándolo.",
            )
            return redirect("studio:disco_detalle", pk=disco.pk)
    return render(
        request,
        "studio/confirmar_eliminar.html",
        {
            "objeto": disco,
            "tipo": "Disco de la discografía",
            "volver_url": "studio:disco_lista",
        },
    )


# =========================
# 3. SALAS DE ESTUDIO (RF03, RF09)
# =========================
@login_required
def sala_lista_view(request):
    q = request.GET.get("q", "").strip()
    tipo = request.GET.get("tipo", "").strip()
    estado = request.GET.get("estado", "").strip()

    salas = SalaEstudio.objects.all()
    if q:
        salas = salas.filter(
            Q(nombre__icontains=q)
            | Q(codigo__icontains=q)
            | Q(equipamiento_destacado__icontains=q)
        )
    if tipo:
        salas = salas.filter(tipo=tipo)
    if estado:
        salas = salas.filter(estado=estado)

    paginator = Paginator(salas.order_by("nombre"), 6)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "studio/sala_lista.html",
        {
            "page_obj": page_obj,
            "q": q,
            "tipo": tipo,
            "estado": estado,
            "tipos": SalaEstudio.TIPOS,
            "estados": SalaEstudio.ESTADOS,
            "indicadores": obtener_indicadores_chile(),
        },
    )


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def sala_crear_view(request):
    form = SalaEstudioForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        sala = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_CREAR,
            "SalaEstudio",
            sala.codigo,
            f"Registró sala '{sala.nombre}' (${sala.tarifa_bloque_clp:,} CLP/bloque).",
        )
        messages.success(request, f"Sala '{sala.nombre}' creada correctamente.")
        return redirect("studio:sala_lista")
    return render(request, "studio/sala_form.html", {"form": form, "modo": "Nueva Sala de Estudio"})


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def sala_editar_view(request, pk):
    sala = get_object_or_404(SalaEstudio, pk=pk)
    form = SalaEstudioForm(request.POST or None, instance=sala)
    if request.method == "POST" and form.is_valid():
        sala = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_EDITAR,
            "SalaEstudio",
            sala.codigo,
            f"Actualizó sala '{sala.nombre}' (Estado: {sala.get_estado_display()}).",
        )
        messages.success(request, f"Sala '{sala.nombre}' actualizada.")
        return redirect("studio:sala_lista")
    return render(request, "studio/sala_form.html", {"form": form, "sala": sala, "modo": "Editar Sala"})


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def sala_eliminar_view(request, pk):
    sala = get_object_or_404(SalaEstudio, pk=pk)
    if request.method == "POST":
        nombre = sala.nombre
        codigo = sala.codigo
        try:
            sala.delete()
            registrar_historial(
                request.user,
                HistorialOperacion.ACCION_ELIMINAR,
                "SalaEstudio",
                codigo,
                f"Eliminó la sala '{nombre}' ({codigo}).",
            )
            messages.success(request, f"Sala '{nombre}' eliminada.")
            return redirect("studio:sala_lista")
        except ProtectedError:
            messages.error(
                request,
                f"No se puede eliminar '{nombre}' porque tiene reservas o eventos asociados. Puedes cambiarla a 'En Mantenimiento'.",
            )
            return redirect("studio:sala_lista")
    return render(
        request,
        "studio/confirmar_eliminar.html",
        {"objeto": sala, "tipo": "Sala de Estudio", "volver_url": "studio:sala_lista"},
    )


# =========================
# 4. PEDIDOS / RESERVAS DE DISCOS (RF03, RF04, RF09, RF10, RF15 QR)
# =========================
@login_required
def pedido_lista_view(request):
    es_staff = _es_staff_estudio(request.user)
    q = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "").strip()
    tipo_solicitud = request.GET.get("tipo_solicitud", "").strip()

    pedidos = PedidoDisco.objects.select_related("disco", "usuario")
    if not es_staff:
        pedidos = pedidos.filter(usuario=request.user)

    if q:
        pedidos = pedidos.filter(
            Q(codigo_pedido__icontains=q)
            | Q(disco__titulo__icontains=q)
            | Q(usuario__username__icontains=q)
            | Q(usuario__first_name__icontains=q)
        )
    if estado:
        pedidos = pedidos.filter(estado=estado)
    if tipo_solicitud:
        pedidos = pedidos.filter(tipo_solicitud=tipo_solicitud)

    paginator = Paginator(pedidos.order_by("-creado_en"), 8)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "studio/pedido_lista.html",
        {
            "page_obj": page_obj,
            "q": q,
            "estado": estado,
            "tipo_solicitud": tipo_solicitud,
            "estados": PedidoDisco.ESTADOS,
            "tipos": PedidoDisco.TIPOS_SOLICITUD,
            "es_staff": es_staff,
        },
    )


@login_required
def pedido_crear_view(request):
    initial = {}
    disco_id = request.GET.get("disco")
    if disco_id:
        disco_pre = Disco.objects.filter(pk=disco_id, activo=True).first()
        if disco_pre:
            initial["disco"] = disco_pre
            initial["tipo_solicitud"] = (
                PedidoDisco.TIPO_RESERVA if disco_pre.es_preventa else PedidoDisco.TIPO_COMPRA
            )

    form = PedidoDiscoForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        pedido_obj = form.save(commit=False)
        try:
            pedido = crear_pedido_disco(pedido_obj, request.user)
            messages.success(
                request,
                f"¡Solicitud {pedido.codigo_pedido} creada! Se reservaron {pedido.cantidad} unidad(es) de '{pedido.disco.titulo}'.",
            )
            return redirect("studio:pedido_detalle", pk=pedido.pk)
        except ValidationError as exc:
            _mostrar_errores_validation(request, exc)

    return render(
        request,
        "studio/pedido_form.html",
        {
            "form": form,
            "modo": "Comprar o Reservar Disco de vamp9",
            "discos_info": list(
                Disco.objects.filter(activo=True).values(
                    "id", "titulo", "precio_clp", "stock_disponible", "es_preventa", "formato"
                )
            ),
        },
    )


@login_required
def pedido_detalle_view(request, pk):
    pedido = get_object_or_404(PedidoDisco.objects.select_related("disco", "usuario"), pk=pk)
    es_staff = _es_staff_estudio(request.user)
    if not es_staff and pedido.usuario != request.user:
        raise PermissionDenied("No tienes permiso para ver pedidos de otros usuarios.")

    qr_payload = (
        f"vamp9 Studio & Discografía | Pedido: {pedido.codigo_pedido} | "
        f"Disco: {pedido.disco.titulo} x{pedido.cantidad} | "
        f"Usuario: {pedido.usuario.username} | Estado: {pedido.get_estado_display()}"
    )
    qr_data_uri = generar_qr_base64(qr_payload)
    return render(
        request,
        "studio/pedido_detalle.html",
        {
            "pedido": pedido,
            "es_staff": es_staff,
            "qr_data_uri": qr_data_uri,
            "indicadores": obtener_indicadores_chile(),
        },
    )


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def pedido_editar_view(request, pk):
    pedido = get_object_or_404(PedidoDisco, pk=pk)
    if not pedido.es_editable:
        messages.error(
            request,
            f"El pedido {pedido.codigo_pedido} está en estado '{pedido.get_estado_display()}' y no puede modificarse.",
        )
        return redirect("studio:pedido_detalle", pk=pedido.pk)

    cantidad_anterior = pedido.cantidad
    form = PedidoDiscoForm(request.POST or None, instance=pedido)
    # Mantener disco fijo en edición para coherencia simple de stock
    form.fields["disco"].disabled = True
    if request.method == "POST" and form.is_valid():
        actualizado = form.save(commit=False)
        diff = actualizado.cantidad - cantidad_anterior
        if diff > 0 and diff > pedido.disco.stock_disponible:
            messages.error(
                request,
                f"Stock insuficiente para aumentar en {diff} unidad(es). Disponible: {pedido.disco.stock_disponible}.",
            )
        else:
            pedido.disco.stock_disponible -= diff
            pedido.disco.save(update_fields=["stock_disponible"])
            actualizado.save()
            registrar_historial(
                request.user,
                HistorialOperacion.ACCION_EDITAR,
                "PedidoDisco",
                actualizado.codigo_pedido,
                f"Editó pedido {actualizado.codigo_pedido} (Cantidad: {actualizado.cantidad}, Total: ${actualizado.total_clp:,}).",
            )
            messages.success(request, f"Pedido {actualizado.codigo_pedido} actualizado.")
            return redirect("studio:pedido_detalle", pk=actualizado.pk)

    return render(
        request,
        "studio/pedido_form.html",
        {"form": form, "pedido": pedido, "modo": f"Editar Pedido {pedido.codigo_pedido}"},
    )


@login_required
@require_POST
def pedido_cambiar_estado_view(request, pk):
    pedido = get_object_or_404(PedidoDisco, pk=pk)
    nuevo_estado = request.POST.get("nuevo_estado", "").strip()
    es_staff = _es_staff_estudio(request.user)

    if not es_staff:
        # Cliente solo puede cancelar su propio pedido mientras está Pendiente
        if pedido.usuario != request.user or nuevo_estado != PedidoDisco.ESTADO_CANCELADO or pedido.estado != PedidoDisco.ESTADO_PENDIENTE:
            raise PermissionDenied("Solo el equipo de vamp9 puede avanzar este estado.")

    try:
        cambiar_estado_pedido(pedido, nuevo_estado, request.user)
        messages.success(
            request,
            f"Estado del pedido {pedido.codigo_pedido} actualizado a '{pedido.get_estado_display()}'.",
        )
    except ValidationError as exc:
        _mostrar_errores_validation(request, exc)

    return redirect("studio:pedido_detalle", pk=pedido.pk)


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def pedido_eliminar_view(request, pk):
    pedido = get_object_or_404(PedidoDisco, pk=pk)
    if request.method == "POST":
        codigo = pedido.codigo_pedido
        if pedido.estado not in (PedidoDisco.ESTADO_CANCELADO, PedidoDisco.ESTADO_ENTREGADO):
            pedido.disco.stock_disponible += pedido.cantidad
            pedido.disco.save(update_fields=["stock_disponible"])
        pedido.delete()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_ELIMINAR,
            "PedidoDisco",
            codigo,
            f"Eliminó pedido {codigo}.",
        )
        messages.success(request, f"Pedido {codigo} eliminado correctamente.")
        return redirect("studio:pedido_lista")
    return render(
        request,
        "studio/confirmar_eliminar.html",
        {"objeto": pedido, "tipo": "Pedido / Reserva de Disco", "volver_url": "studio:pedido_lista"},
    )


# =========================
# 5. RESERVAS DE ESTUDIO (Opción 1 + RF03, RF04, RF09, RF10, RF15 iTunes/QR)
# =========================
@login_required
def reserva_lista_view(request):
    es_staff = _es_staff_estudio(request.user)
    q = request.GET.get("q", "").strip()
    estado = request.GET.get("estado", "").strip()
    sala_id = request.GET.get("sala", "").strip()

    reservas = ReservaSesion.objects.select_related("sala", "usuario")
    if not es_staff:
        reservas = reservas.filter(usuario=request.user)

    if q:
        reservas = reservas.filter(
            Q(codigo_reserva__icontains=q)
            | Q(sala__nombre__icontains=q)
            | Q(usuario__username__icontains=q)
            | Q(referencia_musical__icontains=q)
        )
    if estado:
        reservas = reservas.filter(estado=estado)
    if sala_id:
        reservas = reservas.filter(sala_id=sala_id)

    paginator = Paginator(reservas.order_by("-fecha", "bloque_horario"), 8)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "studio/reserva_lista.html",
        {
            "page_obj": page_obj,
            "q": q,
            "estado": estado,
            "sala_id": sala_id,
            "estados": ReservaSesion.ESTADOS,
            "salas": SalaEstudio.objects.order_by("nombre"),
            "es_staff": es_staff,
        },
    )


@login_required
def reserva_crear_view(request):
    initial = {}
    sala_id = request.GET.get("sala")
    if sala_id:
        sala_pre = SalaEstudio.objects.filter(pk=sala_id).first()
        if sala_pre:
            initial["sala"] = sala_pre

    form = ReservaSesionForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        reserva_obj = form.save(commit=False)
        try:
            reserva = crear_reserva_estudio(reserva_obj, request.user)
            messages.success(
                request,
                f"¡Sesión {reserva.codigo_reserva} reservada en {reserva.sala.nombre} para el {reserva.fecha:%d/%m/%Y} ({reserva.bloque_horario})!",
            )
            return redirect("studio:reserva_detalle", pk=reserva.pk)
        except ValidationError as exc:
            _mostrar_errores_validation(request, exc)

    return render(
        request,
        "studio/reserva_form.html",
        {"form": form, "modo": "Agendar Sesión en vamp9 Studio"},
    )


@login_required
def reserva_detalle_view(request, pk):
    reserva = get_object_or_404(ReservaSesion.objects.select_related("sala", "usuario"), pk=pk)
    es_staff = _es_staff_estudio(request.user)
    if not es_staff and reserva.usuario != request.user:
        raise PermissionDenied("No tienes permisos para consultar reservas de otros artistas.")

    qr_payload = (
        f"vamp9 Studio Check-In | Código: {reserva.codigo_reserva} | "
        f"Sala: {reserva.sala.nombre} | Fecha: {reserva.fecha:%d/%m/%Y} {reserva.bloque_horario} | "
        f"Estado: {reserva.get_estado_display()}"
    )
    qr_data_uri = generar_qr_base64(qr_payload)
    return render(
        request,
        "studio/reserva_detalle.html",
        {
            "reserva": reserva,
            "es_staff": es_staff,
            "qr_data_uri": qr_data_uri,
            "indicadores": obtener_indicadores_chile(),
        },
    )


@login_required
def reserva_editar_view(request, pk):
    reserva = get_object_or_404(ReservaSesion, pk=pk)
    es_staff = _es_staff_estudio(request.user)
    if not es_staff and reserva.usuario != request.user:
        raise PermissionDenied("No puedes editar reservas de otro usuario.")
    if not reserva.es_editable:
        messages.error(
            request,
            f"La reserva {reserva.codigo_reserva} está '{reserva.get_estado_display()}' y no admite modificaciones.",
        )
        return redirect("studio:reserva_detalle", pk=reserva.pk)
    if not es_staff and reserva.estado != ReservaSesion.ESTADO_PENDIENTE:
        raise PermissionDenied("Solo puedes editar tu reserva mientras esté en estado Pendiente.")

    form = ReservaSesionForm(request.POST or None, instance=reserva)
    if request.method == "POST" and form.is_valid():
        actualizada = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_EDITAR,
            "ReservaSesion",
            actualizada.codigo_reserva,
            f"Modificó reserva {actualizada.codigo_reserva} ({actualizada.sala.nombre}, {actualizada.fecha:%d/%m/%Y} {actualizada.bloque_horario}).",
        )
        messages.success(request, f"Reserva {actualizada.codigo_reserva} actualizada.")
        return redirect("studio:reserva_detalle", pk=actualizada.pk)

    return render(
        request,
        "studio/reserva_form.html",
        {"form": form, "reserva": reserva, "modo": f"Editar Reserva {reserva.codigo_reserva}"},
    )


@login_required
@require_POST
def reserva_cambiar_estado_view(request, pk):
    reserva = get_object_or_404(ReservaSesion, pk=pk)
    nuevo_estado = request.POST.get("nuevo_estado", "").strip()
    es_staff = _es_staff_estudio(request.user)

    if not es_staff:
        if reserva.usuario != request.user or nuevo_estado != ReservaSesion.ESTADO_CANCELADA or reserva.estado != ReservaSesion.ESTADO_PENDIENTE:
            raise PermissionDenied("Solo productores o administradores pueden cambiar a este estado.")

    try:
        cambiar_estado_reserva(reserva, nuevo_estado, request.user)
        messages.success(
            request,
            f"Reserva {reserva.codigo_reserva} actualizada a '{reserva.get_estado_display()}'.",
        )
    except ValidationError as exc:
        _mostrar_errores_validation(request, exc)

    return redirect("studio:reserva_detalle", pk=reserva.pk)


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def reserva_eliminar_view(request, pk):
    reserva = get_object_or_404(ReservaSesion, pk=pk)
    if request.method == "POST":
        codigo = reserva.codigo_reserva
        reserva.delete()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_ELIMINAR,
            "ReservaSesion",
            codigo,
            f"Eliminó la reserva de estudio {codigo}.",
        )
        messages.success(request, f"Reserva {codigo} eliminada.")
        return redirect("studio:reserva_lista")
    return render(
        request,
        "studio/confirmar_eliminar.html",
        {"objeto": reserva, "tipo": "Reserva de Estudio", "volver_url": "studio:reserva_lista"},
    )


# =========================
# 6. EVENTOS SHOWCASE (Opción 4 + Open-Meteo Clima en Vivo)
# =========================
@login_required
def evento_lista_view(request):
    eventos_qs = EventoShowcase.objects.select_related("sala", "disco_destacado").order_by("fecha_hora")
    eventos_con_clima = []
    for ev in eventos_qs:
        clima = obtener_clima_ciudad(ev.latitud, ev.longitud)
        eventos_con_clima.append({"evento": ev, "clima": clima})
    return render(request, "studio/evento_lista.html", {"eventos_con_clima": eventos_con_clima})


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def evento_crear_view(request):
    form = EventoShowcaseForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        evento = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_CREAR,
            "EventoShowcase",
            evento.codigo,
            f"Creó evento showcase '{evento.titulo}' en {evento.ciudad}.",
        )
        messages.success(request, f"Evento '{evento.titulo}' creado correctamente.")
        return redirect("studio:evento_lista")
    return render(request, "studio/evento_form.html", {"form": form, "modo": "Nuevo Evento Showcase"})


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def evento_editar_view(request, pk):
    evento = get_object_or_404(EventoShowcase, pk=pk)
    form = EventoShowcaseForm(request.POST or None, instance=evento)
    if request.method == "POST" and form.is_valid():
        evento = form.save()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_EDITAR,
            "EventoShowcase",
            evento.codigo,
            f"Editó evento showcase '{evento.titulo}'.",
        )
        messages.success(request, f"Evento '{evento.titulo}' actualizado.")
        return redirect("studio:evento_lista")
    return render(request, "studio/evento_form.html", {"form": form, "evento": evento, "modo": "Editar Evento"})


@rol_requerido(PerfilUsuario.ROL_ADMIN)
def evento_eliminar_view(request, pk):
    evento = get_object_or_404(EventoShowcase, pk=pk)
    if request.method == "POST":
        titulo = evento.titulo
        codigo = evento.codigo
        evento.delete()
        registrar_historial(
            request.user,
            HistorialOperacion.ACCION_ELIMINAR,
            "EventoShowcase",
            codigo,
            f"Eliminó evento showcase '{titulo}'.",
        )
        messages.success(request, f"Evento '{titulo}' eliminado.")
        return redirect("studio:evento_lista")
    return render(
        request,
        "studio/confirmar_eliminar.html",
        {"objeto": evento, "tipo": "Evento Showcase", "volver_url": "studio:evento_lista"},
    )


# =========================
# 7. REPORTES Y EXPORTACIÓN CSV / EXCEL / PDF (RF11)
# =========================
def _obtener_datos_reporte(request):
    modulo = request.GET.get("modulo", "pedidos").strip()
    estado = request.GET.get("estado", "").strip()
    fecha_desde = request.GET.get("fecha_desde", "").strip()
    fecha_hasta = request.GET.get("fecha_hasta", "").strip()

    if modulo == "reservas":
        qs = ReservaSesion.objects.select_related("sala", "usuario").order_by("-fecha", "bloque_horario")
        if estado:
            qs = qs.filter(estado=estado)
        if fecha_desde:
            qs = qs.filter(fecha__gte=fecha_desde)
        if fecha_hasta:
            qs = qs.filter(fecha__lte=fecha_hasta)
        headers = ["Código", "Cliente", "Sala", "Fecha", "Bloque", "Servicio", "Estado", "Total CLP"]
        filas = [
            [
                r.codigo_reserva,
                r.usuario.username,
                r.sala.nombre,
                r.fecha.strftime("%d/%m/%Y"),
                r.bloque_horario,
                r.get_tipo_servicio_display(),
                r.get_estado_display(),
                r.total_clp,
            ]
            for r in qs
        ]
        total_monto = qs.aggregate(s=Sum("total_clp"))["s"] or 0
        estados_disponibles = ReservaSesion.ESTADOS
        titulo = "Reporte de Reservas de Estudio — vamp9 Studio"
    else:
        modulo = "pedidos"
        qs = PedidoDisco.objects.select_related("disco", "usuario").order_by("-creado_en")
        if estado:
            qs = qs.filter(estado=estado)
        if fecha_desde:
            qs = qs.filter(creado_en__date__gte=fecha_desde)
        if fecha_hasta:
            qs = qs.filter(creado_en__date__lte=fecha_hasta)
        headers = ["Código", "Cliente", "Disco", "Modalidad", "Cant.", "Entrega", "Estado", "Total CLP"]
        filas = [
            [
                p.codigo_pedido,
                p.usuario.username,
                p.disco.titulo,
                p.get_tipo_solicitud_display(),
                p.cantidad,
                p.get_tipo_entrega_display(),
                p.get_estado_display(),
                p.total_clp,
            ]
            for p in qs
        ]
        total_monto = qs.aggregate(s=Sum("total_clp"))["s"] or 0
        estados_disponibles = PedidoDisco.ESTADOS
        titulo = "Reporte de Pedidos y Preventas de Discografía — vamp9"

    return {
        "modulo": modulo,
        "estado": estado,
        "fecha_desde": fecha_desde,
        "fecha_hasta": fecha_hasta,
        "headers": headers,
        "filas": filas,
        "total_registros": len(filas),
        "total_monto": total_monto,
        "estados_disponibles": estados_disponibles,
        "titulo": titulo,
    }


@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def reportes_view(request):
    data = _obtener_datos_reporte(request)
    formato_export = request.GET.get("export", "").strip().lower()

    if formato_export == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="vamp9_reporte_{data["modulo"]}.csv"'
        response.write("\ufeff")
        writer = csv.writer(response, delimiter=";")
        writer.writerow([data["titulo"]])
        writer.writerow([f"Generado: {timezone.localtime().strftime('%d/%m/%Y %H:%M')}"])
        writer.writerow([])
        writer.writerow(data["headers"])
        for fila in data["filas"]:
            writer.writerow(fila)
        writer.writerow([])
        writer.writerow(["TOTAL REGISTROS", data["total_registros"], "", "", "", "", "TOTAL CLP", data["total_monto"]])
        return response

    if formato_export == "xlsx":
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = f"Reporte {data['modulo'].capitalize()}"
        ws.append([data["titulo"]])
        ws["A1"].font = Font(bold=True, size=13, color="E11D48")
        ws.append([f"Generado el {timezone.localtime().strftime('%d/%m/%Y %H:%M')} — Filtros: estado={data['estado'] or 'Todos'}"])
        ws.append([])
        ws.append(data["headers"])
        header_fill = PatternFill(start_color="1E1B4B", end_color="1E1B4B", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        for cell in ws[4]:
            cell.fill = header_fill
            cell.font = header_font
        for fila in data["filas"]:
            ws.append(fila)
        ws.append([])
        ws.append(["TOTAL REGISTROS", data["total_registros"], "", "", "", "", "TOTAL CLP", data["total_monto"]])
        for col in ws.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=10)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 42)
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        response = HttpResponse(
            buf.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = f'attachment; filename="vamp9_reporte_{data["modulo"]}.xlsx"'
        return response

    if formato_export == "pdf":
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=28, rightMargin=28, topMargin=36, bottomMargin=36)
        styles = getSampleStyleSheet()
        elementos = [
            Paragraph(f"<b>{data['titulo']}</b>", styles["Title"]),
            Paragraph(
                f"Generado: {timezone.localtime().strftime('%d/%m/%Y %H:%M')} | "
                f"Registros: {data['total_registros']} | Total: ${data['total_monto']:,} CLP",
                styles["Normal"],
            ),
            Spacer(1, 14),
        ]
        tabla_datos = [data["headers"]] + [
            [str(col)[:26] if idx != len(fila) - 1 else f"${int(col):,}" for idx, col in enumerate(fila)]
            for fila in data["filas"]
        ]
        if len(tabla_datos) == 1:
            tabla_datos.append(["Sin registros para los filtros seleccionados"] + [""] * (len(data["headers"]) - 1))

        tabla = Table(tabla_datos, repeatRows=1)
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elementos.append(tabla)
        doc.build(elementos)
        buf.seek(0)
        response = HttpResponse(buf.getvalue(), content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="vamp9_reporte_{data["modulo"]}.pdf"'
        return response

    return render(request, "studio/reportes.html", data)


# =========================
# 8. HISTORIAL DE OPERACIONES (RF12)
# =========================
@rol_requerido(PerfilUsuario.ROL_ADMIN, PerfilUsuario.ROL_PRODUCTOR)
def historial_lista_view(request):
    perfil = obtener_perfil(request.user)
    q = request.GET.get("q", "").strip()
    accion = request.GET.get("accion", "").strip()
    entidad = request.GET.get("entidad", "").strip()

    registros = HistorialOperacion.objects.select_related("usuario")
    if not perfil.es_admin:
        # Productor ve sus propias acciones y movimientos operativos (no gestión de perfiles/roles de terceros)
        registros = registros.filter(
            Q(usuario=request.user) | Q(entidad__in=["Disco", "PedidoDisco", "ReservaSesion", "EventoShowcase"])
        )

    if q:
        registros = registros.filter(
            Q(detalle__icontains=q)
            | Q(referencia_id__icontains=q)
            | Q(usuario__username__icontains=q)
        )
    if accion:
        registros = registros.filter(accion=accion)
    if entidad:
        registros = registros.filter(entidad=entidad)

    entidades_unicas = (
        HistorialOperacion.objects.values_list("entidad", flat=True).distinct().order_by("entidad")
    )
    paginator = Paginator(registros.order_by("-fecha_hora"), 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "studio/historial_lista.html",
        {
            "page_obj": page_obj,
            "q": q,
            "accion": accion,
            "entidad": entidad,
            "acciones": HistorialOperacion.ACCIONES,
            "entidades": entidades_unicas,
        },
    )
