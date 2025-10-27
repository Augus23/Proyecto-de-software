// src/services/sitesService.js

const API_URL = "http://127.0.0.1:5000/api/sites"; 
// 👆 reemplazá XX por el número de tu grupo

export async function fetchSites({ page = 1, perPage = 6, orderBy = "latest", name } = {}) {
  const params = new URLSearchParams();
  params.append("page", page);
  params.append("per_page", perPage);
  params.append("order_by", orderBy);
  if (name) params.append("name", name);

  const url = `${API_URL}?${params.toString()}`;

  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Error ${response.status}`);
    }

    const data = await response.json();

    // Normalizar distintas formas de respuesta:
    // - API propia: { meta: ..., items: [...] }
    // - servicio anterior: { data: [...] }
    // - o la API que devuelve directamente un array
    if (Array.isArray(data)) return data;
    if (Array.isArray(data.items)) return data.items;
    if (Array.isArray(data.data)) return data.data;

    return [];
  } catch (error) {
    console.error("Error al obtener los sitios:", error);
    return [];
  }
}
