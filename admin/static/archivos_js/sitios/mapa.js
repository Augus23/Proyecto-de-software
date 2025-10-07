document.addEventListener("DOMContentLoaded", function () {
    const mapDiv = document.getElementById("map");
    if (!mapDiv) return;

    const lat = parseFloat(mapDiv.dataset.lat);
    const lng = parseFloat(mapDiv.dataset.lon);
    const nombre = mapDiv.dataset.nombre || "";
    const ciudad = mapDiv.dataset.ciudad || "";
    const provincia = mapDiv.dataset.provincia || "";

    crearMapaConMarcador({
        lat,
        lng,
        nombre,
        ciudad,
        provincia,
        mapId: "map",
        zoom: 15,
        interactivo: false
    });
});