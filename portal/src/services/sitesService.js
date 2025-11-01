// src/services/sitesService.js

const API_URL = "http://127.0.0.1:5000/api/sites";

function buildUrl(paramsObj = {}) {
  const params = new URLSearchParams();
  Object.entries(paramsObj).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") params.append(k, v);
  });
  return `${API_URL}?${params.toString()}`;
}

export async function fetchSites({ page = 1, perPage = 6, orderBy = "latest", name, province } = {}) {
  const url = buildUrl({ page, per_page: perPage, order_by: orderBy, name, province });
  try {
    console.debug("[fetchSites] GET", url);
    const resp = await fetch(url, { mode: "cors" });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const data = await resp.json();
    console.debug("[fetchSites] data", data);

    if (Array.isArray(data)) return data;
    if (data && Array.isArray(data.items)) return data.items;
    if (data && Array.isArray(data.data)) return data.data;
    return [];
  } catch (err) {
    console.error("[fetchSites] error", err);
    return [];
  }
}
