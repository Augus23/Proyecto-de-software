<template>
  <div id="app">
    <!-- Encabezado -->
    <header class="header">
      <h1 class="logo">Portal de Sitios</h1>
      <nav class="nav">
        <RouterLink to="/">Inicio</RouterLink>
        <RouterLink to="/listado">Listado</RouterLink>
        <RouterLink to="/contacto">Contacto</RouterLink>
      </nav>
    </header>

    <!-- Contenido principal -->
    <main class="main-content">
      <RouterView />
    </main>

    <!-- Pie de página -->
    <footer class="footer">
      <p>© {{ new Date().getFullYear() }} Portal de Sitios — Todos los derechos reservados</p>
    </footer>
  </div>
</template>

<script setup>
import { RouterView, RouterLink } from "vue-router";
</script>

<style>
/* Estilos generales */
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body, html, #app {
  height: 100%;
  font-family: "Segoe UI", Roboto, sans-serif;
  background-color: #f7f7f7;
  color: #333;
}

/* Header */
.header {
  background-color: #004080;
  color: white;
  padding: 1rem;
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.2rem;
  font-weight: bold;
}

.nav {
  display: flex;
  gap: 1rem;
}

.nav a {
  color: white;
  text-decoration: none;
  font-size: 0.95rem;
}

.nav a:hover {
  text-decoration: underline;
}

/* Contenido principal */
.main-content {
  flex: 1;
  padding: 1rem;
  min-height: calc(100vh - 150px);
}

/* Footer */
.footer {
  background-color: #eaeaea;
  text-align: center;
  padding: 1rem;
  font-size: 0.85rem;
  color: #555;
}

/* Responsive */
@media (max-width: 600px) {
  .header {
    flex-direction: column;
    align-items: flex-start;
  }
  .nav {
    margin-top: 0.5rem;
    flex-direction: column;
    gap: 0.5rem;
  }
}
</style>
