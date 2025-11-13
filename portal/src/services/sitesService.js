// src/services/sitesService.js

const API_BASE =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

// ensure no trailing slash, then append endpoint path
const API_URL =
  `${API_BASE.replace(/\/+$/, "")}/api/sites`;

function buildUrl(paramsObj = {}) {
    const params = new URLSearchParams();
    if (paramsObj.page) params.set("page", paramsObj.page);
    if (paramsObj.perPage) params.set("per_page", paramsObj.perPage);
    if (paramsObj.orderBy) params.set("order_by", paramsObj.orderBy);
    if (paramsObj.name) params.set("name", paramsObj.name);
    if (paramsObj.city) params.set("city", paramsObj.city);
    if (paramsObj.province) params.set("province", paramsObj.province);

    // tags: aceptar Array o String (coma-separada)
    if (paramsObj.tags) {
        if (Array.isArray(paramsObj.tags)) {
            if (paramsObj.tags.length) params.set("tags", paramsObj.tags.join(","));
        } else if (typeof paramsObj.tags === "string" && paramsObj.tags.trim() !== "") {
            params.set("tags", paramsObj.tags);
        }
    }

    if (typeof paramsObj.favorites !== "undefined") {
        params.set("favorites", paramsObj.favorites ? "1" : "0");
    }
    if (paramsObj.lat) params.set("lat", paramsObj.lat);
    if (paramsObj.long) params.set("long", paramsObj.long);
    if (paramsObj.radius) params.set("radius", paramsObj.radius);
    return `${API_URL}?${params.toString()}`;
}

export async function fetchSites({
    page = 1,
    perPage = 12,
    orderBy = "latest",
    name,
    city,
    province,
    tags,
    favorites,
    lat,
    long,
    radius,
} = {}) {
    const url = buildUrl({
        page,
        perPage,
        orderBy,
        name,
        city,
        province,
        tags,
        favorites,
        lat,
        long,
        radius,
    });
    const res = await fetch(url, { credentials: "include" });
    if (!res.ok) {
        const text = await res.text();
        throw new Error(`API error ${res.status}: ${text}`);
    }
    const json = await res.json();
    return {
        items: json.items || [],
        meta: json.meta || { page, per_page: perPage, total: 0 },
    };
}
