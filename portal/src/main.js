import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";

// import "./assets/main.css";
import auth from "./services/authService";

// Inicializar sesión antes de montar la app
auth.init().finally(() => {
  createApp(App).use(router).mount("#app");
});
