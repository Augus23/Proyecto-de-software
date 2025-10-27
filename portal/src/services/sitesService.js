export async function fetchSites(type) {
  const endpointMap = {
    mostVisited: "/api/sites?sort=visits",
    bestRated: "/api/sites?sort=rating",
    recent: "/api/sites?sort=recent",
    favorites: "/api/sites/favorites",
  };

  const res = await fetch(endpointMap[type]);
  if (!res.ok) return [];
  return await res.json();
}
