import { createRouter, createWebHistory } from "vue-router";
import Home from "@/pages/HomePage.vue";

const routes = [
  { path: "/", name: "Home", component: Home },
  //{ path: "/listado", name: "Listado", component: () => import("@/pages/Listado.vue") },
  //{ path: "/sitio/:id", name: "Detalle", component: () => import("@/pages/Detalle.vue") },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
