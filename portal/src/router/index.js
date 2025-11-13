import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/pages/HomePage.vue";
import SitesList from "@/pages/SitesList.vue";

const routes = [
  { path: "/", name: "Home", component: HomePage },
  { path: "/sitios", name: "SitesList", component: SitesList },
  { path: "/listado", redirect: { name: "SitesList" } }, // redirect compatible con enlaces existentes
];

export default createRouter({ history: createWebHistory(), routes });
