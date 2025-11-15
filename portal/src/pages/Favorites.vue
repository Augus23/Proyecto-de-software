<template>
  <div class="page">
    <h1>Mis favoritos</h1>
    <p class="subtitle">Sitios turísticos que marcaste como favoritos</p>
    
    <div class="empty-state">
      <p>No has marcado ningún sitio como favorito todavía.</p>
      <RouterLink to="/sitios" class="btn-primary">
        Explorar sitios
      </RouterLink>
    </div>
  </div>
</template>

<style scoped>
.page {
  padding: 2rem 0;
}

h1 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
  color: #212121;
}

.subtitle {
  color: #616161;
  margin-bottom: 2rem;
}

.empty-state {
  text-align: center;
  padding: 4rem 2rem;
  background: white;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.empty-state p {
  color: #757575;
  margin-bottom: 1.5rem;
}

.btn-primary {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  background: #1976d2;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-weight: 500;
  transition: all 0.2s;
}

.btn-primary:hover {
  background: #1565c0;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.3);
}
</style>