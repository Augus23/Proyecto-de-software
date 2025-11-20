// src/services/sitesService.js
import constants from "@/constants.js";
const API_BASE = constants.API_BASE;

export async function fetchSites(params = {}) {
  const {
    page = 1,
    perPage = 12,
    orderBy = "latest",
    name,
    city,
    province,
    tags,
    lat,
    long,
    radius,
    favorites
  } = params;

  const qs = new URLSearchParams();
  qs.set("page", page);
  qs.set("per_page", perPage);
  qs.set("order_by", orderBy);
  if (name) qs.set("name", name);
  if (city) qs.set("city", city);
  if (province) qs.set("province", province);
  if (Array.isArray(tags) && tags.length) qs.set("tags", tags.join(","));
  if (typeof lat === "number" && typeof long === "number") {
    qs.set("lat", lat);
    qs.set("long", long);
    if (radius) qs.set("radius", radius);
  }
  if (favorites) qs.set("favorites", "1");

  const url = `${API_BASE}/api/sites?${qs.toString()}`;
  const res = await fetch(url, { credentials: "include" });
  if (!res.ok) throw new Error(`fetchSites ${res.status}`);
  const body = await res.json();
  return {
    items: Array.isArray(body.data) ? body.data : [],
    meta: body.meta || { page, per_page: perPage, total: 0 }
  };
}
