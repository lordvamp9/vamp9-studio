// vamp9 studio & discografía — Theme Switcher (Light Default / Dark), Apple Music Player & API Helpers
document.addEventListener("DOMContentLoaded", () => {
  const ICON_SPRITE = document.body.dataset.iconSprite || "/static/img/icons.svg";

  const svgIcon = (name, cls = "v9-icon") =>
    `<svg class="${cls}" aria-hidden="true"><use href="${ICON_SPRITE}#${name}"></use></svg>`;

  // =========================================================================
  // 1. Light / Dark Mode Switcher (Default: Light)
  // =========================================================================
  const root = document.documentElement;
  const themeBtn = document.getElementById("btn-theme-toggle");

  const applyTheme = (theme) => {
    const clean = theme === "dark" ? "dark" : "light";
    root.setAttribute("data-theme", clean);
    root.setAttribute("data-bs-theme", clean);
    localStorage.setItem("vamp9_theme", clean);
    if (themeBtn) {
      themeBtn.innerHTML = clean === "dark" ? svgIcon("icon-sun") : svgIcon("icon-moon");
      themeBtn.setAttribute(
        "title",
        clean === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro"
      );
      themeBtn.setAttribute(
        "aria-label",
        clean === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro"
      );
    }
    window.dispatchEvent(new CustomEvent("vamp9:themechange", { detail: { theme: clean } }));
  };

  const initialTheme = localStorage.getItem("vamp9_theme") || "light";
  applyTheme(initialTheme);

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
      applyTheme(current === "dark" ? "light" : "dark");
    });
  }

  // =========================================================================
  // 2. Apple Music Style Floating Preview Player
  // =========================================================================
  const playerBar = document.getElementById("v9-player-bar");
  const playerCover = document.getElementById("v9-player-cover");
  const playerTitle = document.getElementById("v9-player-title");
  const playerArtist = document.getElementById("v9-player-artist");
  const playerToggle = document.getElementById("v9-player-toggle");
  const playerClose = document.getElementById("v9-player-close");
  const playerProgress = document.getElementById("v9-player-progress");
  const playerTime = document.getElementById("v9-player-time");

  const audio = new Audio();
  let activeUrl = "";
  let activeBtn = null;

  const formatTime = (sec) => {
    if (!Number.isFinite(sec)) return "0:00";
    const m = Math.floor(sec / 60);
    const s = Math.floor(sec % 60);
    return `${m}:${s < 10 ? "0" : ""}${s}`;
  };

  const syncButtonsUI = () => {
    document.querySelectorAll(".js-play-preview").forEach((btn) => {
      const isThisPlaying = !audio.paused && btn.dataset.preview === activeUrl;
      btn.classList.toggle("is-playing", isThisPlaying);
      btn.innerHTML = isThisPlaying ? svgIcon("icon-pause") : svgIcon("icon-play");
    });
    if (playerToggle) {
      playerToggle.innerHTML = audio.paused ? svgIcon("icon-play") : svgIcon("icon-pause");
    }
  };

  const playPreview = (btn) => {
    const url = btn.dataset.preview;
    if (!url) return;

    if (activeUrl === url) {
      if (audio.paused) {
        audio.play().catch(() => {});
      } else {
        audio.pause();
      }
      syncButtonsUI();
      return;
    }

    activeUrl = url;
    activeBtn = btn;
    audio.src = url;
    audio.play().catch(() => {});

    if (playerBar) {
      playerCover.src = btn.dataset.cover || "";
      playerCover.style.display = btn.dataset.cover ? "block" : "none";
      playerTitle.textContent = btn.dataset.title || "Preview de audio";
      playerArtist.textContent = btn.dataset.artist || "vamp9 studio";
      playerBar.classList.add("is-visible");
      document.body.classList.add("has-player");
    }
    syncButtonsUI();
  };

  document.addEventListener("click", (e) => {
    const btn = e.target.closest(".js-play-preview");
    if (btn) {
      e.preventDefault();
      e.stopPropagation();
      playPreview(btn);
    }
  });

  if (playerToggle) {
    playerToggle.addEventListener("click", () => {
      if (!activeUrl) return;
      if (audio.paused) {
        audio.play().catch(() => {});
      } else {
        audio.pause();
      }
      syncButtonsUI();
    });
  }

  if (playerClose) {
    playerClose.addEventListener("click", () => {
      audio.pause();
      audio.currentTime = 0;
      activeUrl = "";
      activeBtn = null;
      if (playerBar) playerBar.classList.remove("is-visible");
      document.body.classList.remove("has-player");
      syncButtonsUI();
    });
  }

  audio.addEventListener("timeupdate", () => {
    if (!playerProgress || !audio.duration) return;
    playerProgress.value = Math.round((audio.currentTime / audio.duration) * 100);
    if (playerTime) {
      playerTime.textContent = `${formatTime(audio.currentTime)} / ${formatTime(audio.duration)}`;
    }
  });

  audio.addEventListener("ended", () => {
    syncButtonsUI();
  });

  if (playerProgress) {
    playerProgress.addEventListener("input", () => {
      if (audio.duration) {
        audio.currentTime = (playerProgress.value / 100) * audio.duration;
      }
    });
  }

  // =========================================================================
  // 3. iTunes Search API Live Widget (Reserva de Estudio & Nuevo Disco)
  // =========================================================================
  const btnBuscarItunes = document.getElementById("btn-buscar-itunes");
  const inputItunes = document.getElementById("input-itunes-query");
  const resultadosDiv = document.getElementById("itunes-resultados");

  if (btnBuscarItunes && inputItunes && resultadosDiv) {
    const modo = btnBuscarItunes.dataset.modo || "reserva";

    const ejecutarBusqueda = async () => {
      const q = inputItunes.value.trim();
      if (!q) {
        resultadosDiv.innerHTML =
          '<div class="v9-muted small">Escribe el nombre de una canción o artista para buscar.</div>';
        return;
      }
      resultadosDiv.innerHTML =
        '<div class="v9-muted small"><span class="spinner-border spinner-border-sm me-2"></span>Consultando iTunes Search API...</div>';
      try {
        const resp = await fetch(`/api/externa/itunes/?q=${encodeURIComponent(q)}&limit=4`);
        const data = await resp.json();
        if (data.error) {
          resultadosDiv.innerHTML = `<div class="alert alert-warning py-2 small mb-0">${data.error}</div>`;
          return;
        }
        if (!data.resultados || data.resultados.length === 0) {
          resultadosDiv.innerHTML =
            '<div class="v9-muted small">No se encontraron pistas para esa búsqueda.</div>';
          return;
        }
        resultadosDiv.innerHTML = data.resultados
          .map((item) => {
            const safeTrack = (item.track || "").replace(/"/g, "&quot;");
            const safeArtist = (item.artista || "").replace(/"/g, "&quot;");
            const safeCover = (item.portada || "").replace(/"/g, "&quot;");
            const safePreview = (item.preview_url || "").replace(/"/g, "&quot;");
            return `
              <div class="d-flex align-items-center gap-3 p-2 rounded-3 mb-2 v9-card-subtle">
                <img src="${safeCover}" alt="" width="48" height="48" class="rounded-2 object-fit-cover flex-shrink-0">
                <div class="flex-grow-1 min-w-0">
                  <div class="fw-semibold text-truncate v9-text small">${safeTrack}</div>
                  <div class="small v9-muted text-truncate">${safeArtist} · ${item.genero || "Música"}</div>
                </div>
                ${
                  safePreview
                    ? `<button type="button" class="v9-icon-btn js-play-preview flex-shrink-0"
                        data-preview="${safePreview}"
                        data-title="${safeTrack}"
                        data-artist="${safeArtist}"
                        data-cover="${safeCover}"
                        title="Escuchar preview 30s">${svgIcon("icon-play", "v9-icon v9-icon-sm")}</button>`
                    : ""
                }
                <button type="button" class="btn btn-sm btn-v9-accent-soft flex-shrink-0 btn-usar-itunes"
                  data-track="${safeTrack}"
                  data-artist="${safeArtist}"
                  data-cover="${safeCover}"
                  data-preview="${safePreview}">
                  ${svgIcon("icon-check", "v9-icon v9-icon-sm me-1")}Usar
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
            btn.classList.remove("btn-v9-accent-soft");
            btn.classList.add("btn-success");
            btn.innerHTML = `${svgIcon("icon-check", "v9-icon v9-icon-sm me-1")}Aplicado`;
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

  // =========================================================================
  // 4. Dynamic Order Calculator (Comprar / Reservar Disco)
  // =========================================================================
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
        resumenBox.innerHTML =
          '<span class="v9-muted small">Selecciona un disco para ver precio y stock en tiempo real.</span>';
        return;
      }
      if (selectModalidad && d.es_preventa) {
        selectModalidad.value = "RESERVA_PREVENTA";
      }
      const total = d.precio_clp * cant;
      const badgePrev = d.es_preventa
        ? '<span class="badge bg-warning text-dark">Preventa / Reserva</span>'
        : '<span class="badge bg-success">Compra Directa</span>';
      resumenBox.innerHTML = `
        <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
          <div>
            <div class="fw-semibold v9-text">${d.titulo}</div>
            <div class="small v9-muted mt-1">Stock disponible: <strong class="v9-text">${d.stock_disponible}</strong> · ${badgePrev}</div>
          </div>
          <div class="text-end">
            <div class="small v9-muted">${cant} × $${d.precio_clp.toLocaleString("es-CL")} CLP</div>
            <div class="fs-4 fw-bold v9-accent-text">$${total.toLocaleString("es-CL")} CLP</div>
          </div>
        </div>
      `;
    };

    selectDisco.addEventListener("change", actualizarResumen);
    inputCantidad.addEventListener("input", actualizarResumen);
    actualizarResumen();
  }

  // =========================================================================
  // 5. One-Click Demo Credentials Autofill (Login Page)
  // =========================================================================
  const demoBtns = document.querySelectorAll(".js-fill-demo");
  if (demoBtns.length > 0) {
    const userInput = document.getElementById("id_username");
    const passInput = document.getElementById("id_password");
    const feedbackEl = document.getElementById("demo-fill-feedback");

    demoBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const u = btn.dataset.demoUser || "";
        const p = btn.dataset.demoPass || "";
        if (userInput) userInput.value = u;
        if (passInput) passInput.value = p;

        demoBtns.forEach((b) => (b.style.borderColor = ""));
        btn.style.borderColor = "var(--v9-accent)";

        if (feedbackEl) {
          feedbackEl.textContent = `Credenciales de "${u}" completadas. Presiona "Entrar al Sistema".`;
          feedbackEl.classList.remove("d-none");
        }
        const submitBtn = document.querySelector('form button[type="submit"]');
        if (submitBtn) submitBtn.focus();
      });
    });
  }
});
