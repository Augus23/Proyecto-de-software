function crearMapaConMarcador({lat, lng, nombre, ciudad, provincia, mapId = "map", zoom = 13, interactivo = false}) {
    const map = L.map(mapId).setView([lat, lng], zoom);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; OpenStreetMap contributors'
    }).addTo(map);

    const marker = L.marker([lat, lng]).addTo(map)
        .bindPopup(`<b>${nombre}</b><br>${ciudad}, ${provincia}`)
        .openPopup();

    if (interactivo) {
        map.on('click', function(e) {
            marker.setLatLng(e.latlng);
            if (document.getElementById('latitud')) document.getElementById('latitud').value = e.latlng.lat.toFixed(6);
            if (document.getElementById('longitud')) document.getElementById('longitud').value = e.latlng.lng.toFixed(6);
        });
    }
}