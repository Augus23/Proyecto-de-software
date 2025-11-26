import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/pages/HomePage.vue";
import SitesList from "@/pages/SitesList.vue";
import SitesDetail from "@/pages/SitesDetail.vue";
import auth from "@/services/authService";

const routes = [
  { path: "/", name: "Home", component: HomePage },
  { path: "/sitios", name: "SitesList", component: SitesList },
  { path: "/sitios/:id", name: "SitesDetail", component: SitesDetail },
  { path: "/contacto", name: "Contacto", component: () => import("@/pages/Contacto.vue") },
  { path: "/listado", redirect: { name: "SitesList" } }, // redirect compatible con enlaces existentes
  {
    path: "/sitios/:siteId/reviews",
    name: "SiteReviews",
    redirect: (to) => ({ name: "SitesDetail", params: { id: to.params.siteId }, query: to.query })
  },

  // Rutas protegidas (requieren autenticación)
  {
    path: "/mis-resenas",
    name: "MyReviews",
    component: () => import("@/pages/MyReviews.vue"),
    meta: { requiresAuth: true },
  },
  {
    path: "/favoritos",
    name: "Favorites",
    component: () => import("@/pages/Favorites.vue"),
    meta: { requiresAuth: true },
  },

  // Perfil
  {
    path: "/perfil",
    name: "perfil",
    component: () => import("../pages/Profile.vue"),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Guard para rutas protegidas
router.beforeEach((to) => {
  if (to.meta.requiresAuth && !auth.user.value) {
    auth.loginWithGoogle(to.fullPath);
    return false;
  }
});

export default router;
