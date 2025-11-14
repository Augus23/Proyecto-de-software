import { createRouter, createWebHistory } from "vue-router";
import HomePage from "@/pages/HomePage.vue";
import SitesList from "@/pages/SitesList.vue";
import ReviewPage from "@/pages/ReviewPage.vue";

const routes = [
  { path: "/", name: "Home", component: HomePage },
  { path: "/sitios", name: "SitesList", component: SitesList },
  { path: "/listado", redirect: { name: "SitesList" } }, // redirect compatible con enlaces existentes
  { path: "/sitios/:siteId/reviews", name: "SiteReviews", component: ReviewPage, props: true },
];

export default createRouter({ history: createWebHistory(), routes });
