// vamp9 Studio & Discografía — Interacciones dinámicas (iTunes API + Audio + Calculadora)
document.addEventListener("DOMContentLoaded", () => {
  // Evitar que suenen dos audios simultáneamente
  document.addEventListener(
    "play",
    (e) => {
      if (e.target.tagName === "AUDIO") {
        document.querySelectorAll("audio").forEach((aud) => {
          if (aud !== e.target) aud.pause();
        });
      }
    },
    true
  );

  // Buscador dinámico iTunes Search API (usado en Reserva de Estudio y Formulario de Discos)
  const btnBuscarItunes = document.getElementById("btn-buscar-itunes");
  const inputItunes = document.getElementById("input-itunes-query");
  const resultadosDiv = document.getElementById("itunes-resultados");

  if (btnBuscarItunes && inputItunes && resultadosDiv) {
    const modo = btnBuscarItunes.dataset.modo || "reserva";

    const ejecutarBusqueda = async () => {
      const q = inputItunes.value.trim();
      if (!q) {
        resultadosDiv.innerHTML =
          '<div class="text-warning small">Escribe el nombre de una canción o artista para buscar.</div>';
        return;
      }
      resultadosDiv.innerHTML =
        '<div class="text-muted-v9 small"><span class="spinner-border spinner-border-sm me-2"></span>Consultando iTunes Search API...</div>';
      try {
        const resp = await fetch(`/api/externa/itunes/?q=${encodeURIComponent(q)}&limit=4`);
        const data = await resp.json();
        if (data.error) {
          resultadosDiv.innerHTML = `<div class="alert alert-warning py-2 small mb-0">${data.error}</div>`;
          return;
        }
        if (!data.resultados || data.resultados.length === 0) {
          resultadosDiv.innerHTML =
            '<div class="text-muted-v9 small">No se encontraron pistas para esa búsqueda.</div>';
          return;
        }
        resultadosDiv.innerHTML = data.resultados
          .map((item, idx) => {
            const safeTrack = (item.track || "").replace(/"/g, "&quot;");
            const safeArtist = (item.artista || "").replace(/"/g, "&quot;");
            const safeCover = (item.portada || "").replace(/"/g, "&quot;");
            const safePreview = (item.preview_url || "").replace(/"/g, "&quot;");
            return `
              <div class="d-flex align-items-center gap-3 p-2 rounded-3 mb-2" style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08);">
                <img src="${safeCover}" alt="" width="52" height="52" class="rounded-2 object-fit-cover flex-shrink-0">
                <div class="flex-grow-1 min-w-0">
                  <div class="fw-semibold text-truncate">${safeTrack}</div>
                  <div class="small text-muted-v9 text-truncate">${safeArtist} · ${item.genero || "Música"}</div>
                  ${safePreview ? `<audio controls class="audio-mini mt-1" src="${safePreview}"></audio>` : ""}
                </div>
                <button type="button" class="btn btn-sm btn-outline-vamp flex-shrink-0 btn-usar-itunes"
                  data-track="${safeTrack}"
                  data-artist="${safeArtist}"
                  data-cover="${safeCover}"
                  data-preview="${safePreview}"
                  data-idx="${idx}">
                  <i class="bi bi-check2-circle me-1"></i>Usar
                </button>
              </div>
            `;
          })
          .join("");

        resultadosDiv.querySelectorAll(".btn-usar-itunes").forEach((btn) => {
          btn.addEventListener("click", () => {
            const track = btn.dataset.track;
            const artist = btn.dataset.artist;
            const cover = btn.dataset.cover;
            const preview = btn.dataset.preview;

            if (modo === "disco") {
              const portadaEl = document.getElementById("id_portada_url");
              const previewEl = document.getElementById("id_preview_audio_url");
              const trackEl = document.getElementById("id_track_destacado");
              if (portadaEl) portadaEl.value = cover;
              if (previewEl) previewEl.value = preview;
              if (trackEl && !trackEl.value) trackEl.value = track;
            } else {
              const refEl = document.getElementById("id_referencia_musical");
              const prevEl = document.getElementById("id_referencia_preview_url");
              const covEl = document.getElementById("id_referencia_portada_url");
              if (refEl) refEl.value = `${track} — ${artist}`;
              if (prevEl) prevEl.value = preview;
              if (covEl) covEl.value = cover;
            }
            btn.classList.remove("btn-outline-vamp");
            btn.classList.add("btn-success");
            btn.innerHTML = '<i class="bi bi-check-lg me-1"></i>Aplicado';
          });
        });
      } catch (err) {
        resultadosDiv.innerHTML =
          '<div class="alert alert-danger py-2 small mb-0">Error al consultar la API de iTunes.</div>';
      }
    };

    btnBuscarItunes.addEventListener("click", ejecutarBusqueda);
    inputItunes.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        ejecutarBusqueda();
      }
    });
  }

  // Calculadora dinámica para Comprar / Reservar Discos
  const discosDataEl = document.getElementById("discos-json-data");
  const selectDisco = document.getElementById("id_disco");
  const inputCantidad = document.getElementById("id_cantidad");
  const selectModalidad = document.getElementById("id_tipo_solicitud");
  const resumenBox = document.getElementById("pedido-resumen-dinamico");

  if (discosDataEl && selectDisco && inputCantidad && resumenBox) {
    const discos = JSON.parse(discosDataEl.textContent || "[]");
    const byId = {};
    discos.forEach((d) => {
      byId[String(d.id)] = d;
    });

    const actualizarResumen = () => {
      const d = byId[selectDisco.value];
      const cant = Math.max(1, parseInt(inputCantidad.value || "1", 10));
      if (!d) {
        resumenBox.innerHTML = '<span class="text-muted-v9 small">Selecciona un disco para ver precio y stock en tiempo real.</span>';
        return;
      }
      if (selectModalidad && d.es_preventa) {
        selectModalidad.value = "RESERVA_PREVENTA";
      }
      const total = d.precio_clp * cant;
      const badgePrev = d.es_preventa
        ? '<span class="badge bg-warning text-dark">Modalidad Preventa / Reserva</span>'
        : '<span class="badge bg-success">Disponible para Compra Directa</span>';
      resumenBox.innerHTML = `
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
          <div>
            <div class="fw-semibold">${d.titulo}</div>
            <div class="small text-muted-v9">Stock disponible: <strong>${d.stock_disponible}</strong> · ${badgePrev}</div>
          </div>
          <div class="text-end">
            <div class="small text-muted-v9">${cant} × $${d.precio_clp.toLocaleString("es-CL")} CLP</div>
            <div class="fs-4 fw-bold text-white">$${total.toLocaleString("es-CL")} CLP</div>
          </div>
        </div>
      `;
    };

    selectDisco.addEventListener("change", actualizarResumen);
    inputCantidad.addEventListener("input", actualizarResumen);
    actualizarResumen();
  }
});
