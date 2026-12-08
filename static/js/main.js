/* ==========================================================================
   UserControl · Comportamiento de la interfaz (v1.0)
   Responsable de integración en el repositorio: Odalis (feature/frontend)

   - Menú lateral adaptable (móvil).
   - Mensajes flash con cierre manual y automático.
   - Animación de los contadores del dashboard.
   - Actualización periódica del contador de usuarios vía /api/estadisticas.
   - Validación en el cliente de campos obligatorios y coincidencia de contraseñas.
   - Mostrar/ocultar contraseña e indicador de seguridad.

   NOTA v1.0: la validación del cliente NO comprueba el formato del correo
   ni la longitud mínima de la contraseña, para que los errores intencionales
   BUG-002 y BUG-003 puedan reproducirse desde la interfaz.
   ========================================================================== */
(function () {
  "use strict";

  /* ---------------- Menú lateral ---------------- */
  function iniciarMenu() {
    var sidebar = document.getElementById("sidebar");
    var overlay = document.querySelector(".sidebar-overlay");
    if (!sidebar) return;

    function abrir() {
      sidebar.classList.add("is-open");
      if (overlay) overlay.hidden = false;
      document.body.classList.add("menu-open");
    }
    function cerrar() {
      sidebar.classList.remove("is-open");
      if (overlay) overlay.hidden = true;
      document.body.classList.remove("menu-open");
    }

    document.querySelectorAll("[data-sidebar-open]").forEach(function (b) {
      b.addEventListener("click", abrir);
    });
    document.querySelectorAll("[data-sidebar-close]").forEach(function (b) {
      b.addEventListener("click", cerrar);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") cerrar();
    });
  }

  /* ---------------- Mensajes flash ---------------- */
  function cerrarFlash(flash) {
    flash.classList.add("is-leaving");
    setTimeout(function () { flash.remove(); }, 300);
  }

  function iniciarFlash() {
    document.querySelectorAll("[data-flash]").forEach(function (flash) {
      var boton = flash.querySelector("[data-flash-close]");
      if (boton) boton.addEventListener("click", function () { cerrarFlash(flash); });
      setTimeout(function () { if (flash.isConnected) cerrarFlash(flash); }, 7000);
    });
  }

  /* ---------------- Contadores animados ---------------- */
  function animarNumero(el, destino) {
    var reducir = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducir || destino <= 0) { el.textContent = String(destino); return; }
    var duracion = 900;
    var inicio = null;
    function paso(t) {
      if (!inicio) inicio = t;
      var p = Math.min((t - inicio) / duracion, 1);
      var suavizado = 1 - Math.pow(1 - p, 3);
      el.textContent = String(Math.round(destino * suavizado));
      if (p < 1) requestAnimationFrame(paso);
    }
    requestAnimationFrame(paso);
  }

  function iniciarContadores() {
    document.querySelectorAll("[data-count-to]").forEach(function (el) {
      animarNumero(el, parseInt(el.getAttribute("data-count-to"), 10) || 0);
    });
  }

  /* ---------------- Contador en vivo ---------------- */
  function refrescarEstadisticas() {
    if (!window.fetch) return;
    fetch("/api/estadisticas", { headers: { "Accept": "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (datos) {
        if (!datos) return;
        document.querySelectorAll("[data-stat]").forEach(function (el) {
          var clave = el.getAttribute("data-stat");
          if (!(clave in datos)) return;
          var nuevo = String(datos[clave]);
          if (el.textContent.trim() !== nuevo) {
            el.textContent = nuevo;
            el.classList.remove("is-bump");
            void el.offsetWidth; // reinicia la animación
            el.classList.add("is-bump");
          }
        });
      })
      .catch(function () { /* sin conexión con el servidor: se ignora */ });
  }

  function iniciarContadorEnVivo() {
    if (!document.querySelector("[data-stat]")) return;
    setInterval(function () {
      if (document.visibilityState === "visible") refrescarEstadisticas();
    }, 15000);
  }

  /* ---------------- Formularios ---------------- */
  function mostrarError(input, mensaje) {
    var campo = input.closest(".field");
    var error = document.querySelector('[data-error-for="' + input.name + '"]');
    if (campo) campo.classList.toggle("has-error", Boolean(mensaje));
    if (error) {
      error.hidden = !mensaje;
      var texto = error.querySelector("span");
      if (texto) texto.textContent = mensaje || "";
    }
  }

  function validarCampo(input, form) {
    var valor = input.value.trim();
    if (input.hasAttribute("data-required") && !valor) {
      var etiqueta = input.getAttribute("data-label") || "Este campo";
      return etiqueta + " es obligatorio.";
    }
    var coincidir = input.getAttribute("data-match");
    if (coincidir && valor) {
      var otro = form.querySelector('[name="' + coincidir + '"]');
      if (otro && otro.value !== input.value) return "Las contraseñas no coinciden.";
    }
    // BUG-002 y BUG-003 (intencionales, v1.0): no se valida el formato del
    // correo ni la longitud mínima de la contraseña.
    return "";
  }

  function iniciarValidacion() {
    document.querySelectorAll("form[data-validate]").forEach(function (form) {
      var campos = form.querySelectorAll("input[name]");

      form.addEventListener("submit", function (e) {
        var primerError = null;
        campos.forEach(function (input) {
          var mensaje = validarCampo(input, form);
          mostrarError(input, mensaje);
          if (mensaje && !primerError) primerError = input;
        });
        if (primerError) {
          e.preventDefault();
          primerError.focus();
        }
      });

      campos.forEach(function (input) {
        input.addEventListener("input", function () {
          if (input.closest(".field.has-error")) mostrarError(input, validarCampo(input, form));
        });
        input.addEventListener("blur", function () {
          if (input.value) mostrarError(input, validarCampo(input, form));
        });
      });

      form.addEventListener("reset", function () {
        campos.forEach(function (input) { mostrarError(input, ""); });
        var medidor = form.querySelector("[data-strength]");
        if (medidor) {
          medidor.removeAttribute("data-level");
          medidor.querySelector(".strength__text").textContent = "Seguridad de la contraseña";
        }
      });
    });
  }

  /* ---------------- Mostrar / ocultar contraseña ---------------- */
  function iniciarVerPassword() {
    document.querySelectorAll("[data-toggle-password]").forEach(function (boton) {
      boton.addEventListener("click", function () {
        var input = document.getElementById(boton.getAttribute("data-toggle-password"));
        if (!input) return;
        var visible = input.type === "password";
        input.type = visible ? "text" : "password";
        boton.classList.toggle("is-visible", visible);
        boton.setAttribute("aria-label", visible ? "Ocultar contraseña" : "Mostrar contraseña");
      });
    });
  }

  /* ---------------- Indicador de seguridad (solo informativo) ---------------- */
  function calcularNivel(pwd) {
    if (!pwd) return 0;
    var puntos = 0;
    if (pwd.length >= 8) puntos++;
    if (pwd.length >= 12) puntos++;
    if (/[A-Z]/.test(pwd) && /[a-z]/.test(pwd)) puntos++;
    if (/\d/.test(pwd)) puntos++;
    if (/[^A-Za-z0-9]/.test(pwd)) puntos++;
    return Math.max(1, Math.min(4, puntos));
  }

  function iniciarMedidor() {
    var fuente = document.querySelector("[data-strength-source]");
    var medidor = document.querySelector("[data-strength]");
    if (!fuente || !medidor) return;
    var textos = ["Seguridad de la contraseña", "Débil", "Regular", "Buena", "Fuerte"];
    fuente.addEventListener("input", function () {
      var nivel = calcularNivel(fuente.value);
      if (nivel) medidor.setAttribute("data-level", String(nivel));
      else medidor.removeAttribute("data-level");
      medidor.querySelector(".strength__text").textContent = textos[nivel];
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    iniciarMenu();
    iniciarFlash();
    iniciarContadores();
    iniciarContadorEnVivo();
    iniciarValidacion();
    iniciarVerPassword();
    iniciarMedidor();
  });
})();
