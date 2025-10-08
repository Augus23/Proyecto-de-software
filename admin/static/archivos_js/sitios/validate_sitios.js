document.getElementById("historial-filtros").addEventListener("submit", function(e) {
  const desde = document.querySelector("[name='fecha_inicio']").value;
  const hasta = document.querySelector("[name='fecha_fin']").value;
  console.log("Validando fechas:", desde, hasta);   

  if (desde && hasta && new Date(desde) > new Date(hasta)) {
    alert("La fecha de inicio no puede ser mayor que la fecha de fin");
    e.preventDefault();
  }
});
