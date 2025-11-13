import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/pages/HomePage.vue";
import SitesList from "@/pages/SitesList.vue";
import SitesDetail from "@/pages/SitesDetail.vue"; 

const routes = [
  { path: "/", name: "Home", component: HomePage },
  { path: "/sitios", name: "SitesList", component: SitesList },
  { path: "/sitios/:id", name: "SitesDetail", component: SitesDetail }, 
  { path: "/listado", redirect: { name: "SitesList" } },
];
export default createRouter({
  history: createWebHistory(),
  routes,
});
