// src/services/sitesService.js
import constants from "../constants.js";
const API_BASE = constants.VITE_API_URL || "http://127.0.0.1:5000";

export async function fetchSites({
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
} = {}) {
  const qs = new URLSearchParams();
  qs.set("page", String(page));
  qs.set("per_page", String(perPage));
  qs.set("order_by", orderBy);
  if (name) qs.set("name", name);
  if (city) qs.set("city", city);
  if (province) qs.set("province", province);
  if (Array.isArray(tags) && tags.length) qs.set("tags", tags.join(","));
  if (typeof lat === "number" && typeof long === "number") {
    qs.set("lat", String(lat));
    qs.set("long", String(long));
    if (radius) qs.set("radius", String(radius));
  }
  if (favorites) qs.set("favorites", "1");

  const res = await fetch(`${API_BASE}/api/sites?${qs.toString()}`,
    favorites ? { credentials: 'include' } : undefined
  );
  if (!res.ok) throw new Error(`fetchSites ${res.status}`);
  const body = await res.json();

  // API pública: { data, meta }
  const items = Array.isArray(body.data) ? body.data : [];
  const meta = body.meta || { page, per_page: perPage, total: items.length };
  return { items, meta };
}
