(function(){
  const form = document.querySelector('.filtros-bar');
  if(!form) return;

  function showOverlay(messages){
    let overlay = document.querySelector('.flash-overlay');
    if(!overlay){
      overlay = document.createElement('div');
      overlay.className = 'flash-overlay';
      const container = document.createElement('div');
      container.className = 'flash-container';
      const flash = document.createElement('div');
      flash.className = 'flash flash-error';
      const content = document.createElement('div');
      content.innerHTML = messages.map(msg => `<p>${msg}</p>`).join('');
      const btn = document.createElement('button');
      btn.className = 'flash-close';
      btn.textContent = 'Aceptar';
      btn.addEventListener('click', () => {
        overlay.style.display = 'none';
      });
      flash.appendChild(content);
      flash.appendChild(btn);
      container.appendChild(flash);
      overlay.appendChild(container);
      document.body.appendChild(overlay);
    } else {
      const flash = overlay.querySelector('.flash.flash-error');
      if(flash){
        const existingContent = flash.querySelector('div');
        if(existingContent){
          existingContent.innerHTML = messages.map(msg => `<p>${msg}</p>`).join('');
        }
      }
      overlay.style.display = 'block';
    }
  }

  form.addEventListener('submit', function(e){
    const minInput = form.querySelector('input[name="puntuacion_min"]');
    const maxInput = form.querySelector('input[name="puntuacion_max"]');
    const fiInput = form.querySelector('input[name="fecha_inicio"]');
    const ffInput = form.querySelector('input[name="fecha_fin"]');

    const errors = [];

    // Chequeo de fechas como en _filtros_sitios: fecha_desde <= fecha_hasta
    const fiVal = fiInput && fiInput.value ? fiInput.value : null;
    const ffVal = ffInput && ffInput.value ? ffInput.value : null;
    if(fiVal && ffVal){
      const fi = new Date(fiVal);
      const ff = new Date(ffVal);
      if(fi > ff){
        errors.push("Rango de fechas inválido: 'desde' es posterior a 'hasta'.");
        fiInput.classList.add('is-invalid');
        ffInput.classList.add('is-invalid');
      } else {
        fiInput.classList.remove('is-invalid');
        ffInput.classList.remove('is-invalid');
      }
    }

    // Chequeo de puntuación: 1..5 y min <= max
    const minVal = (minInput && minInput.value) ? parseInt(minInput.value, 10) : null;
    const maxVal = (maxInput && maxInput.value) ? parseInt(maxInput.value, 10) : null;
    if(minVal !== null && (isNaN(minVal) || minVal < 1 || minVal > 5)){
      errors.push('Puntuación mínima inválida (1–5).');
      minInput.classList.add('is-invalid');
    } else if(minInput) {
      minInput.classList.remove('is-invalid');
    }
    if(maxVal !== null && (isNaN(maxVal) || maxVal < 1 || maxVal > 5)){
      errors.push('Puntuación máxima inválida (1–5).');
      maxInput.classList.add('is-invalid');
    } else if(maxInput) {
      maxInput.classList.remove('is-invalid');
    }
    if(minVal !== null && maxVal !== null && minVal > maxVal){
      errors.push('Rango de puntuación inválido: min > max.');
      minInput.classList.add('is-invalid');
      maxInput.classList.add('is-invalid');
    }

    if(errors.length){
      e.preventDefault();
      showOverlay(errors);
    }
  });
})();
