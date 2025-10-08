// mapa.js
function crearMapaConMarcador({lat, lng, mapId, zoom = 13, interactivo = true}) {
    const map = L.map(mapId).setView([lat, lng], zoom);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    const marker = L.marker([lat, lng]).addTo(map);

    if(interactivo){
        map.on('click', function(e){
            const newLat = e.latlng.lat.toFixed(6);
            const newLng = e.latlng.lng.toFixed(6);
            marker.setLatLng(e.latlng);
            document.getElementById('latitud').value = newLat;
            document.getElementById('longitud').value = newLng;
        });
    }

    return map;
}

// Inicializar mapa al cargar la página
document.addEventListener("DOMContentLoaded", function () {
    const lat = parseFloat(document.getElementById('latitud').value) || -34.6037;
    const lng = parseFloat(document.getElementById('longitud').value) || -58.3816;

    crearMapaConMarcador({
        lat,
        lng,
        mapId: 'map',
        zoom: 13,
        interactivo: true
    });
});
