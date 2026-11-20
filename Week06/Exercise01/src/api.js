// Every call to an outside API lives in this file. All of them are free OpenStreetMap services
// except OpenWeather, which is optional and needs the user's own key.
//   Nominatim  - address <-> coordinates (geocoding)
//   Valhalla   - isochrones (area reachable in N minutes) and a travel-time matrix, on OSM roads
//   Overpass   - venues (cafés, restaurants, ...) from the OSM database
//   OpenWeather - current weather at the chosen place (optional)
"use strict";

const NOMINATIM = "https://nominatim.openstreetmap.org";
const VALHALLA = "https://valhalla1.openstreetmap.de";
const OVERPASS = "https://overpass-api.de/api/interpreter";
const OVERPASS_MIRROR = "https://overpass.private.coffee/api/interpreter";
const OPENWEATHER = "https://api.openweathermap.org/data/2.5/weather";

const SERVICE_NAMES = [[NOMINATIM, "Nominatim"], [VALHALLA, "Valhalla"], [OVERPASS, "Overpass"],
  [OVERPASS_MIRROR, "Overpass mirror"], [OPENWEATHER, "OpenWeather"]];

/** fetch + JSON, retrying twice when a free server is busy (429 / 502 / 503 / 504). */
async function getJson(url, options, retries = 2) {
  const res = await fetch(url, options);
  if (res.ok) return res.json();
  if (retries > 0 && [429, 502, 503, 504].includes(res.status)) {
    await new Promise((r) => setTimeout(r, 2000));
    return getJson(url, options, retries - 1);
  }
  let detail = "";
  try { detail = (await res.json()).error || ""; } catch { /* not JSON */ }
  const service = (SERVICE_NAMES.find(([base]) => url.startsWith(base)) || [, "API"])[1];
  throw new Error(`${service} answered ${res.status} ${res.statusText}${detail ? `: ${detail}` : ""}`);
}

// The public Nominatim server allows about 1 request per second, so calls are spaced out.
let lastNominatim = 0;
async function nominatim(path) {
  const wait = lastNominatim + 1100 - Date.now();
  if (wait > 0) await new Promise((r) => setTimeout(r, wait));
  lastNominatim = Date.now();
  return getJson(`${NOMINATIM}${path}`, { headers: { "Accept-Language": "en,vi" } });
}

// Ho Chi Minh City bounding box (west, north, east, south), used to prefer local matches.
const HCMC_VIEWBOX = "106.35,11.17,107.03,10.37";

/**
 * Address -> {lat, lon, name} or null.
 * Nominatim often misses Vietnamese addresses written without accents or with old district names
 * ("District 5" no longer exists after the 2025 merger), so it tries, in order:
 *   1. the text as typed, inside Ho Chi Minh City
 *   2. the text without "District N / Quận N", inside Ho Chi Minh City
 *   3. both again anywhere in Vietnam
 */
async function geocode(query) {
  const stripped = query.replace(/,?\s*(district|quận|quan|q\.)\s*\d+/gi, "").replace(/\s+,/g, ",").trim();
  const texts = stripped && stripped !== query ? [query, stripped] : [query];
  for (const bounded of [1, 0]) {
    for (const q of texts) {
      const area = bounded ? `&viewbox=${HCMC_VIEWBOX}&bounded=1` : "";
      const [hit] = await nominatim(`/search?format=jsonv2&limit=1&countrycodes=vn${area}&q=${encodeURIComponent(q)}`);
      if (hit) return { lat: +hit.lat, lon: +hit.lon, name: hit.display_name };
    }
  }
  return null;
}

/** Coordinates -> short readable address. */
async function reverseGeocode(lat, lon) {
  const d = await nominatim(`/reverse?format=jsonv2&zoom=17&lat=${lat}&lon=${lon}`);
  return d.display_name || `${lat.toFixed(5)}, ${lon.toFixed(5)}`;
}

/** GeoJSON polygon of the area reachable from (lat, lon) within `minutes`. */
async function isochrone(lat, lon, minutes, costing) {
  const body = {
    locations: [{ lat, lon }],
    costing,
    contours: [{ time: minutes }],
    polygons: true,
    denoise: 0.5,
    generalize: 30,
  };
  const fc = await getJson(`${VALHALLA}/isochrone?json=${encodeURIComponent(JSON.stringify(body))}`);
  return fc.features[0];
}

/** Travel time in minutes from every source to every target: result[s][t] (null = no route). */
async function travelTimes(sources, targets, costing) {
  const data = await getJson(`${VALHALLA}/sources_to_targets`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      sources: sources.map(({ lat, lon }) => ({ lat, lon })),
      targets: targets.map(({ lat, lon }) => ({ lat, lon })),
      costing,
    }),
  });
  // Newer Valhalla returns rows (one per source); older versions return one flat list.
  const rows = Array.isArray(data.sources_to_targets[0])
    ? data.sources_to_targets
    : sources.map((_, s) => data.sources_to_targets.slice(s * targets.length, (s + 1) * targets.length));
  return rows.map((row) => row.map((cell) => (cell && cell.time != null ? cell.time / 60 : null)));
}

const VENUE_FILTERS = {
  cafe: ['nwr["amenity"="cafe"]'],
  restaurant: ['nwr["amenity"="restaurant"]'],
  library: ['nwr["amenity"="library"]'],
  park: ['nwr["leisure"="park"]'],
  bar: ['nwr["amenity"="bar"]', 'nwr["amenity"="pub"]'],
  fast_food: ['nwr["amenity"="fast_food"]'],
};

/** Venues of the chosen kinds within `radius` metres of a point. */
async function venuesAround(lat, lon, radius, kinds) {
  const around = `(around:${Math.round(radius)},${lat},${lon})`;
  const parts = kinds.flatMap((k) => VENUE_FILTERS[k].map((f) => `${f}${around};`)).join("\n");
  const query = `[out:json][timeout:25];\n(\n${parts}\n);\nout center tags 300;`;
  let data;
  try {
    data = await getJson(OVERPASS, { method: "POST", body: new URLSearchParams({ data: query }) });
  } catch (err) {
    // The main Overpass server is often busy; fall back to a public mirror once.
    data = await getJson(OVERPASS_MIRROR, { method: "POST", body: new URLSearchParams({ data: query }) }, 0);
  }
  return data.elements.map((el) => {
    const t = el.tags || {};
    const pos = el.type === "node" ? el : el.center;
    if (!pos) return null;
    const kind = t.leisure === "park" ? "park"
      : t.amenity === "pub" ? "bar"
      : t.amenity;
    return {
      id: `${el.type}/${el.id}`,
      kind,
      name: t.name || t["name:en"] || null,
      lat: pos.lat,
      lon: pos.lon,
      hours: t.opening_hours || null,
      address: [t["addr:housenumber"], t["addr:street"]].filter(Boolean).join(" ") || null,
    };
  }).filter(Boolean);
}

/** Current weather, or null when there is no key. */
async function currentWeather(lat, lon, apiKey) {
  if (!apiKey) return null;
  const d = await getJson(`${OPENWEATHER}?lat=${lat}&lon=${lon}&units=metric&appid=${encodeURIComponent(apiKey)}`);
  return {
    temp: d.main.temp, feels: d.main.feels_like, humidity: d.main.humidity,
    main: d.weather[0].main, text: d.weather[0].description, icon: d.weather[0].icon,
  };
}
