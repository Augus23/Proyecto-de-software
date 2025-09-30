document.getElementById("form-filtros").addEventListener("submit", function(e) {
  const desde = document.querySelector("[name='fecha_desde']").value;
  const hasta = document.querySelector("[name='fecha_hasta']").value;
  console.log("Validando fechas:", desde, hasta);   

  if (desde && hasta && new Date(desde) > new Date(hasta)) {
    alert("La fecha 'Desde' no puede ser mayor que 'Hasta'");
    e.preventDefault();
  }
});
