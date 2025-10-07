// sitios_form.js

// ================= MAPA ====================
var lat = parseFloat(document.getElementById('latitud').value) || -34.6037;
var lng = parseFloat(document.getElementById('longitud').value) || -58.3816;

var map = L.map('map').setView([lat, lng], 13);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);

// Marcador inicial
var marker = L.marker([lat, lng]).addTo(map);

// Evento click para seleccionar o mover marcador
map.on('click', function(e) {
    var newLat = e.latlng.lat.toFixed(6);
    var newLng = e.latlng.lng.toFixed(6);
    marker.setLatLng(e.latlng);
    document.getElementById('latitud').value = newLat;
    document.getElementById('longitud').value = newLng;
});

// ================= VALIDACIONES ====================
const form = document.getElementById('form-sitio');
const alertCentral = document.getElementById('alert-central');
const alertText = document.getElementById('alert-text');

form.addEventListener('submit', function(e){
    let hayErrores = false;

    // Limpiar errores previos
    document.querySelectorAll('.error-msg').forEach(el => {
        el.style.display = 'none';
        el.querySelector('.error-text').innerText = '';
    });

    // ----- NOMBRE -----
    const nombre = document.getElementById('nombre').value.trim();
    if(nombre.length < 3){
        const div = document.getElementById('error-nombre');
        div.querySelector('.error-text').innerText = "El nombre debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- DESCRIPCIÓN BREVE -----
    const descBreve = document.getElementById('descripcion_breve').value.trim();
    if(descBreve.length < 5){
        const div = document.getElementById('error-descripcion_breve');
        div.querySelector('.error-text').innerText = "La descripción breve debe tener al menos 5 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- DESCRIPCIÓN COMPLETA -----
    const descCompleta = document.getElementById('descripcion_completa').value.trim();
    if(descCompleta.length < 10){
        const div = document.getElementById('error-descripcion_completa');
        div.querySelector('.error-text').innerText = "La descripción completa debe tener al menos 10 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- CIUDAD -----
    const ciudad = document.getElementById('ciudad').value.trim();
    if(ciudad.length === 0){
        const div = document.getElementById('error-ciudad');
        div.querySelector('.error-text').innerText = "La ciudad es obligatoria.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- PROVINCIA -----
    const provincia = document.getElementById('provincia').value.trim();
    if(provincia.length === 0){
        const div = document.getElementById('error-provincia');
        div.querySelector('.error-text').innerText = "La provincia es obligatoria.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- LATITUD -----
    const latVal = parseFloat(document.getElementById('latitud').value);
    if(isNaN(latVal) || latVal < -90 || latVal > 90){
        const div = document.getElementById('error-latitud');
        div.querySelector('.error-text').innerText = "Latitud inválida.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- LONGITUD -----
    const lngVal = parseFloat(document.getElementById('longitud').value);
    if(isNaN(lngVal) || lngVal < -180 || lngVal > 180){
        const div = document.getElementById('error-longitud');
        div.querySelector('.error-text').innerText = "Longitud inválida.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- ESTADO DE CONSERVACIÓN -----
    const estado = document.getElementById('estado_conservacion').value;
    if(estado === ""){
        const div = document.getElementById('error-estado_conservacion');
        div.querySelector('.error-text').innerText = "Debe seleccionar un estado.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- AÑO DE INAUGURACIÓN -----
    const anio = parseInt(document.getElementById('anio_inauguracion').value);
    if(isNaN(anio) || anio < 1000 || anio > 2100){
        const div = document.getElementById('error-anio_inauguracion');
        div.querySelector('.error-text').innerText = "Año inválido.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- CATEGORÍA -----
    const categoria = document.getElementById('categoria').value.trim();
    if(categoria.length < 3){
        const div = document.getElementById('error-categoria');
        div.querySelector('.error-text').innerText = "La categoría debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    // ----- MENSAJE CENTRAL -----
    if(hayErrores){
        alertText.innerText = "Algunos campos tienen errores. Por favor revisa los campos en rojo.";
        alertCentral.style.display = 'block';
        setTimeout(() => { alertCentral.style.display = 'none'; }, 2000);
        e.preventDefault();
    }
});

document.addEventListener("DOMContentLoaded", function () {
    const lat = parseFloat(document.getElementById('latitud').value) || -34.6037;
    const lng = parseFloat(document.getElementById('longitud').value) || -58.3816;
    crearMapaConMarcador({
        lat,
        lng,
        nombre: "",
        ciudad: "",
        provincia: "",
        mapId: "map",
        zoom: 13,
        interactivo: true
    });
});
