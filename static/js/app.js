// Mejoras de comodidad. La validación importante se hace en Python.

// 1. Vista previa de la foto y control de tamaño
const campoFoto = document.querySelector("#foto");
if (campoFoto) {
  const vista = document.querySelector("#vista-previa");
  campoFoto.addEventListener("change", () => {
    const archivo = campoFoto.files[0];
    if (vista.src) URL.revokeObjectURL(vista.src);
    vista.hidden = true;
    vista.removeAttribute("src");
    if (!archivo) return;
    const maximo = Number(campoFoto.dataset.maxMb);
    if (archivo.size > maximo * 1024 * 1024) {
      alert(`La foto pesa más de ${maximo} MB. Elige una más liviana.`);
      campoFoto.value = "";
      return;
    }
    vista.src = URL.createObjectURL(archivo);
    vista.hidden = false;
  });
}

// 2. Evitar envíos dobles al presionar varias veces el botón
document.querySelectorAll("form[data-envio-unico]").forEach((formulario) => {
  const boton = formulario.querySelector("button[type=submit]");
  const texto = boton.textContent;
  formulario.addEventListener("submit", () => {
    boton.disabled = true;
    boton.textContent = "Guardando…";
  });
  // Si se vuelve con el botón "Atrás", se reactiva
  window.addEventListener("pageshow", () => {
    boton.disabled = false;
    boton.textContent = texto;
  });
});

// 3. Botón para copiar el código (solo aparece si el navegador lo permite)
const botonCopiar = document.querySelector("[data-copiar]");
if (botonCopiar && navigator.clipboard) {
  botonCopiar.hidden = false;
  botonCopiar.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(botonCopiar.dataset.copiar);
      botonCopiar.textContent = "¡Código copiado!";
    } catch {
      botonCopiar.textContent = "No se pudo copiar: anótalo";
    }
  });
}
