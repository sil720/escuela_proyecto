async function cargarAlumnos() {
  const lista = document.getElementById("lista-alumnos");
  lista.innerHTML = "<li>Cargando alumnos...</li>";

  try {
    // Intento obtener datos desde la API
    const response = await fetch("/api/alumnos/");
    const alumnos = await response.json();

    // Muestro los datos en la interfaz
    lista.innerHTML = "";
    alumnos.forEach(alumno => {
      const li = document.createElement("li");
      li.textContent = `${alumno.nombre} ${alumno.apellido} - DNI: ${alumno.dni}`;
      lista.appendChild(li);
    });

    // Guardo en localStorage para acceso offline
    localStorage.setItem("alumnosCache", JSON.stringify(alumnos));

  } catch (error) {
    console.error("Error cargando alumnos:", error);

    // Si no hay conexión, uso datos cacheados
    const cache = localStorage.getItem("alumnosCache");
    if (cache) {
      const alumnos = JSON.parse(cache);
      lista.innerHTML = "";
      alumnos.forEach(alumno => {
        const li = document.createElement("li");
        li.textContent = `${alumno.nombre} ${alumno.apellido} - DNI: ${alumno.dni}`;
        lista.appendChild(li);
      });
    } else {
      lista.innerHTML = "<li>No hay datos disponibles offline</li>";
    }
  }
}

// Cargar alumnos al iniciar
document.addEventListener("DOMContentLoaded", cargarAlumnos);
