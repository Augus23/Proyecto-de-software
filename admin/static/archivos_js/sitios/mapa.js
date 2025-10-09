// mapa.js
function crearMapaConMarcador({ lat, lng, mapId, zoom = 13, interactivo = true }) {
    const map = L.map(mapId).setView([lat, lng], zoom);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    // Crear marcador
    const marker = L.marker([lat, lng], { draggable: interactivo }).addTo(map);

    // Si es interactivo, permitir moverlo y actualizar inputs
    if (interactivo) {
        map.on('click', function (e) {
            const newLat = e.latlng.lat.toFixed(6);
            const newLng = e.latlng.lng.toFixed(6);
            marker.setLatLng(e.latlng);

            // Actualizar inputs si existen
            const latInput = document.getElementById('latitud');
            const lngInput = document.getElementById('longitud');
            if (latInput) latInput.value = newLat;
            if (lngInput) lngInput.value = newLng;
        });

        // Permitir arrastrar el marcador
        marker.on('dragend', function (e) {
            const pos = marker.getLatLng();
            const newLat = pos.lat.toFixed(6);
            const newLng = pos.lng.toFixed(6);
            const latInput = document.getElementById('latitud');
            const lngInput = document.getElementById('longitud');
            if (latInput) latInput.value = newLat;
            if (lngInput) lngInput.value = newLng;
        });
    }

    return map;
}

// Inicializar mapa al cargar la página
document.addEventListener("DOMContentLoaded", function () {
    const mapDiv = document.getElementById('map');
    if (!mapDiv) return;

    // Leer coordenadas desde data-attributes o inputs
    const lat = parseFloat(mapDiv.dataset.lat) ||
                (document.getElementById('latitud') ? parseFloat(document.getElementById('latitud').value) : -34.6037);
    const lng = parseFloat(mapDiv.dataset.lon) ||
                (document.getElementById('longitud') ? parseFloat(document.getElementById('longitud').value) : -58.3816);

    // Determinar si el mapa debe ser interactivo
    // Si existe el atributo data-editable="false" o no hay inputs de lat/lon, no es interactivo
    const interactivo = mapDiv.dataset.editable !== "false" &&
                        document.getElementById('latitud') && document.getElementById('longitud');

    crearMapaConMarcador({
        lat,
        lng,
        mapId: 'map',
        zoom: 13,
        interactivo
    });
});
