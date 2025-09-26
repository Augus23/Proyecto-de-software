// Inicializar mapa
var map = L.map('map').setView([-34.6037, -58.3816], 13);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap contributors' }).addTo(map);

var marker;
map.on('click', function(e){
    var lat = e.latlng.lat.toFixed(6);
    var lng = e.latlng.lng.toFixed(6);
    if(marker) marker.setLatLng(e.latlng);
    else marker = L.marker(e.latlng).addTo(map);
    document.getElementById('latitud').value = lat;
    document.getElementById('longitud').value = lng;
});

// Validaciones del formulario
const form = document.getElementById('form-sitio');
const alertCentral = document.getElementById('alert-central');
const alertText = document.getElementById('alert-text');

form.addEventListener('submit', function(e){
    let hayErrores = false;
    document.querySelectorAll('.error-msg').forEach(el => {
        el.style.display = 'none';
        el.querySelector('.error-text').innerText = '';
    });

    // Nombre
    const nombre = document.getElementById('nombre').value.trim();
    if(nombre.length < 3){ 
        const div = document.getElementById('error-nombre');
        div.querySelector('.error-text').innerText = "El nombre debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores=true; 
    }

    // Descripción breve
    const descBreve = document.getElementById('descripcion_breve').value.trim();
    if(descBreve.length < 5){
        const div = document.getElementById('error-descripcion_breve');
        div.querySelector('.error-text').innerText = "La descripción breve debe tener al menos 5 caracteres.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Descripción completa
    const descCompleta = document.getElementById('descripcion_completa').value.trim();
    if(descCompleta.length < 10){
        const div = document.getElementById('error-descripcion_completa');
        div.querySelector('.error-text').innerText = "La descripción completa debe tener al menos 10 caracteres.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Ciudad
    const ciudad = document.getElementById('ciudad').value.trim();
    if(ciudad.length === 0){
        const div = document.getElementById('error-ciudad');
        div.querySelector('.error-text').innerText = "La ciudad es obligatoria.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Provincia
    const provincia = document.getElementById('provincia').value.trim();
    if(provincia.length === 0){
        const div = document.getElementById('error-provincia');
        div.querySelector('.error-text').innerText = "La provincia es obligatoria.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Latitud
    const lat = parseFloat(document.getElementById('latitud').value);
    if(isNaN(lat) || lat < -90 || lat > 90){
        const div = document.getElementById('error-latitud');
        div.querySelector('.error-text').innerText = "Latitud inválida.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Longitud
    const lng = parseFloat(document.getElementById('longitud').value);
    if(isNaN(lng) || lng < -180 || lng > 180){
        const div = document.getElementById('error-longitud');
        div.querySelector('.error-text').innerText = "Longitud inválida.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Estado de conservación
    const estado = document.getElementById('estado_conservacion').value;
    if(estado === ""){
        const div = document.getElementById('error-estado_conservacion');
        div.querySelector('.error-text').innerText = "Debe seleccionar un estado.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Año de inauguración
    const anio = parseInt(document.getElementById('anio_inauguracion').value);
    if(isNaN(anio) || anio < 1000 || anio > 2100){
        const div = document.getElementById('error-anio_inauguracion');
        div.querySelector('.error-text').innerText = "Año inválido.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Categoría
    const categoria = document.getElementById('categoria').value.trim();
    if(categoria.length < 3){
        const div = document.getElementById('error-categoria');
        div.querySelector('.error-text').innerText = "La categoría debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores=true;
    }

    // Mostrar mensaje central si hay errores
    if(hayErrores){
        alertText.innerText = "Algunos campos tienen errores. Por favor revisa los campos en rojo.";
        alertCentral.style.display = 'block';
        setTimeout(() => { alertCentral.style.display = 'none'; }, 2000);
        e.preventDefault();
    }
});
