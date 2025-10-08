// form.js
const form = document.getElementById('form-sitio');
const alertCentral = document.getElementById('alert-central');
const alertText = document.getElementById('alert-text');

form.addEventListener('submit', function(e){
    let hayErrores = false;

    document.querySelectorAll('.error-msg').forEach(el => {
        el.style.display = 'none';
        el.querySelector('.error-text').innerText = '';
    });

    const nombre = document.getElementById('nombre').value.trim();
    if(nombre.length < 3){
        const div = document.getElementById('error-nombre');
        div.querySelector('.error-text').innerText = "El nombre debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    const descBreve = document.getElementById('descripcion_breve').value.trim();
    if(descBreve.length < 5){
        const div = document.getElementById('error-descripcion_breve');
        div.querySelector('.error-text').innerText = "La descripción breve debe tener al menos 5 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    const descCompleta = document.getElementById('descripcion_completa').value.trim();
    if(descCompleta.length < 10){
        const div = document.getElementById('error-descripcion_completa');
        div.querySelector('.error-text').innerText = "La descripción completa debe tener al menos 10 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    const ciudad = document.getElementById('ciudad').value.trim();
    if(ciudad.length === 0){
        const div = document.getElementById('error-ciudad');
        div.querySelector('.error-text').innerText = "La ciudad es obligatoria.";
        div.style.display='flex';
        hayErrores = true;
    }

    const provincia = document.getElementById('provincia').value.trim();
    if(provincia.length === 0){
        const div = document.getElementById('error-provincia');
        div.querySelector('.error-text').innerText = "La provincia es obligatoria.";
        div.style.display='flex';
        hayErrores = true;
    }

    const latVal = parseFloat(document.getElementById('latitud').value);
    if(isNaN(latVal) || latVal < -90 || latVal > 90){
        const div = document.getElementById('error-latitud');
        div.querySelector('.error-text').innerText = "Latitud inválida.";
        div.style.display='flex';
        hayErrores = true;
    }

    const lngVal = parseFloat(document.getElementById('longitud').value);
    if(isNaN(lngVal) || lngVal < -180 || lngVal > 180){
        const div = document.getElementById('error-longitud');
        div.querySelector('.error-text').innerText = "Longitud inválida.";
        div.style.display='flex';
        hayErrores = true;
    }

    const estado = document.getElementById('estado_conservacion').value;
    if(estado === ""){
        const div = document.getElementById('error-estado_conservacion');
        div.querySelector('.error-text').innerText = "Debe seleccionar un estado.";
        div.style.display='flex';
        hayErrores = true;
    }

    const anio = parseInt(document.getElementById('anio_inauguracion').value);
    if(isNaN(anio) || anio < 1000 || anio > 2100){
        const div = document.getElementById('error-anio_inauguracion');
        div.querySelector('.error-text').innerText = "Año inválido.";
        div.style.display='flex';
        hayErrores = true;
    }

    const categoria = document.getElementById('categoria').value.trim();
    if(categoria.length < 3){
        const div = document.getElementById('error-categoria');
        div.querySelector('.error-text').innerText = "La categoría debe tener al menos 3 caracteres.";
        div.style.display='flex';
        hayErrores = true;
    }

    if(hayErrores){
        alertText.innerText = "Algunos campos tienen errores. Por favor revisa los campos en rojo.";
        alertCentral.style.display = 'block';
        setTimeout(() => { alertCentral.style.display = 'none'; }, 3000);
        e.preventDefault();
    }
});
