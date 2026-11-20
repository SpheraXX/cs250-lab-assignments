// FairMeet page logic: people list, map, the "fair place" algorithm, results and weather.
"use strict";

const PERSON_COLORS = ["#C2410C", "#1D4ED8", "#15803D", "#7E22CE", "#B45309", "#0E7490"];
const KIND_LABEL = { cafe: "Café", restaurant: "Restaurant", library: "Library", park: "Park", bar: "Bar", fast_food: "Fast food" };
const MAX_CANDIDATES = 25;   // keep the travel-time matrix small for the free public server
const MAX_PEOPLE = 6;

const $ = (id) => document.getElementById(id);
const state = { people: [], active: 0, layers: L.layerGroup(), venues: [], nextId: 1 };

// ------------------------------------------------------------------ map
const map = L.map("map").setView([10.7769, 106.7009], 13);   // Ho Chi Minh City
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors · Routing: Valhalla (FOSSGIS)',
}).addTo(map);
state.layers.addTo(map);

map.on("click", async (e) => {
  const p = state.people[state.active];
  if (!p) return;
  setStatus(`Setting ${p.label}'s start point...`);
  const name = await reverseGeocode(e.latlng.lat, e.latlng.lng).catch(() => "Point on the map");
  setLocation(p, { lat: e.latlng.lat, lon: e.latlng.lng, name });
});

// ------------------------------------------------------------------ people
function addPerson() {
  if (state.people.length >= MAX_PEOPLE) return setStatus(`At most ${MAX_PEOPLE} people.`, true);
  const i = state.people.length;
  state.people.push({
    id: state.nextId++, label: String.fromCharCode(65 + i), color: PERSON_COLORS[i % PERSON_COLORS.length],
    minutes: 20, loc: null, marker: null,
  });
  state.active = i;
  renderPeople();
}

function renderPeople() {
  const ul = $("people");
  ul.innerHTML = "";
  state.people.forEach((p, i) => {
    const li = document.createElement("li");
    li.className = `person${i === state.active ? " active" : ""}`;
    li.innerHTML = `
      <span class="badge" style="background:${p.color}">${p.label}</span>
      <div class="pbody">
        <input type="text" placeholder="Address of person ${p.label}" value="${p.loc ? escapeHtml(shortName(p.loc.name)) : ""}">
        <label class="slider"><span>Travel time: up to <b>${p.minutes}</b> min</span>
          <input type="range" min="5" max="60" step="5" value="${p.minutes}">
        </label>
      </div>
      ${state.people.length > 2 ? '<button type="button" class="remove" aria-label="Remove person">×</button>' : ""}`;
    li.addEventListener("click", () => { state.active = i; markActive(); });
    const input = li.querySelector('input[type="text"]');
    input.addEventListener("keydown", async (e) => {
      if (e.key !== "Enter") return;
      e.preventDefault();
      const q = input.value.trim();
      if (!q) return;
      setStatus(`Looking up “${q}”...`);
      try {
        const hit = await geocode(q);
        if (!hit) return setStatus(`No place found for “${q}”. Add the district or city.`, true);
        setLocation(p, hit);
      } catch (err) { setStatus(`Search failed: ${err.message}`, true); }
    });
    const range = li.querySelector('input[type="range"]');
    range.addEventListener("input", () => {
      p.minutes = +range.value;
      li.querySelector(".slider b").textContent = p.minutes;
    });
    const rm = li.querySelector(".remove");
    if (rm) rm.addEventListener("click", (e) => { e.stopPropagation(); removePerson(i); });
    ul.appendChild(li);
  });
}

function markActive() {
  [...$("people").children].forEach((li, i) => li.classList.toggle("active", i === state.active));
}

function removePerson(i) {
  const [p] = state.people.splice(i, 1);
  if (p.marker) p.marker.remove();
  state.people.forEach((q, j) => { q.label = String.fromCharCode(65 + j); q.color = PERSON_COLORS[j % PERSON_COLORS.length]; });
  state.active = Math.min(state.active, state.people.length - 1);
  state.people.forEach(drawPersonMarker);
  renderPeople();
}

function setLocation(p, loc) {
  p.loc = loc;
  drawPersonMarker(p);
  renderPeople();
  const ready = state.people.filter((q) => q.loc);
  if (ready.length === 1) map.setView([loc.lat, loc.lon], 14);
  else map.fitBounds(L.latLngBounds(ready.map((q) => [q.loc.lat, q.loc.lon])).pad(0.3));
  // move on to the next person who has no location yet
  const next = state.people.findIndex((q) => !q.loc);
  if (next >= 0) { state.active = next; markActive(); }
  setStatus(ready.length >= 2 ? "Ready. Press “Find a fair place”." : "Add one more person.");
}

function drawPersonMarker(p) {
  if (p.marker) p.marker.remove();
  if (!p.loc) return;
  p.marker = L.marker([p.loc.lat, p.loc.lon], {
    icon: L.divIcon({ className: "", html: `<span class="pin" style="background:${p.color}">${p.label}</span>`, iconSize: [28, 28], iconAnchor: [14, 14] }),
    title: `Person ${p.label}`,
  }).addTo(map).bindPopup(`<b>Person ${p.label}</b><br>${escapeHtml(shortName(p.loc.name))}`);
}

// ------------------------------------------------------------------ the fair-place algorithm
async function findFairPlace() {
  const people = state.people.filter((p) => p.loc);
  if (people.length < 2) return setStatus("Add at least two people with an address.", true);
  const kinds = [...document.querySelectorAll(".kind:checked")].map((c) => c.value);
  if (!kinds.length) return setStatus("Choose at least one kind of place.", true);
  const costing = document.querySelector('input[name="mode"]:checked').value;

  $("find").disabled = true;
  state.layers.clearLayers();
  $("results").innerHTML = "";
  $("weather").classList.add("hidden");
  try {
    // Step 1: the area each person can reach in their own time budget (isochrone).
    setStatus("Step 1/4 · Computing the area each person can reach...");
    const areas = [];
    for (const p of people) {   // one at a time, to be polite to the free server
      const area = await isochrone(p.loc.lat, p.loc.lon, p.minutes, costing);
      areas.push(area);
      L.geoJSON(area, { style: { color: p.color, weight: 1.5, fillOpacity: 0.08 } }).addTo(state.layers);
    }

    // Step 2: where all areas overlap.
    setStatus("Step 2/4 · Finding where everyone's areas overlap...");
    let overlap = areas[0];
    for (const a of areas.slice(1)) {
      overlap = overlap && turf.intersect(turf.featureCollection([overlap, a]));
    }
    if (!overlap) {
      const slowest = people.reduce((a, b) => (a.minutes <= b.minutes ? a : b));
      setStatus(`That's too far: the areas do not overlap. Try giving person ${slowest.label} more minutes.`, true);
      map.fitBounds(L.featureGroup(state.layers.getLayers()).getBounds());
      return;
    }
    const overlapLayer = L.geoJSON(overlap, { style: { color: "#14213D", weight: 2, dashArray: "6 4", fillColor: "#F2B48C", fillOpacity: 0.35 } }).addTo(state.layers);
    map.fitBounds(overlapLayer.getBounds().pad(0.4));

    // Step 3: venues of the chosen kinds inside the overlap. Places near the centre of the
    // overlap are the fairest, so search around the centre (fast) instead of the whole area.
    setStatus("Step 3/4 · Looking for places inside the overlap on OpenStreetMap (can take up to 30 s)...");
    const centre = turf.centerOfMass(overlap).geometry.coordinates;   // [lon, lat]
    const [w, s, e, n] = turf.bbox(overlap);
    const halfDiagonal = turf.distance([w, s], [e, n], { units: "meters" }) / 2;
    const radius = Math.max(300, Math.min(1500, halfDiagonal));
    const nearby = await venuesAround(centre[1], centre[0], radius, kinds);
    const inside = nearby.filter((v) => turf.booleanPointInPolygon(turf.point([v.lon, v.lat]), overlap));
    if (!inside.length) {
      return setStatus("No places of these kinds inside the overlap. Add more kinds or more minutes.", true);
    }
    // Prefer named places, closest to the centre of the overlap, to keep the matrix small.
    const candidates = inside
      .sort((a, b) => (!!b.name - !!a.name) || turf.distance(centre, [a.lon, a.lat]) - turf.distance(centre, [b.lon, b.lat]))
      .slice(0, MAX_CANDIDATES);

    // Step 4: real travel times from every person to every candidate, then rank by fairness.
    setStatus(`Step 4/4 · Measuring travel times to ${candidates.length} places...`);
    const times = await travelTimes(people.map((p) => p.loc), candidates, costing);
    const ranked = candidates.map((v, t) => {
      const mins = people.map((_, s) => times[s][t]);
      if (mins.some((m) => m == null)) return null;
      const worst = Math.max(...mins), best = Math.min(...mins);
      return { ...v, mins, worst, gap: worst - best };
    }).filter(Boolean)
      // fairness: smallest worst-case trip first (in whole minutes, so 10.6 and 10.9 count as a
      // tie), then the smallest gap between the fastest and the slowest person
      .sort((a, b) => Math.round(a.worst) - Math.round(b.worst) || a.gap - b.gap);

    // Fast food is shown, but never as the top suggestion.
    const topIdx = ranked.findIndex((v) => v.kind !== "fast_food");
    if (topIdx > 0) ranked.unshift(...ranked.splice(topIdx, 1));

    state.venues = ranked;
    renderResults(people);
    updateShareLink(people, costing, kinds);
    if (ranked[0]) loadWeather(ranked[0]);
  } catch (err) {
    setStatus(`Something went wrong: ${err.message}. The free servers may be busy; try again in a moment.`, true);
  } finally {
    $("find").disabled = false;
  }
}

function renderResults(people) {
  const list = $("results");
  list.innerHTML = "";
  state.venues.forEach((v, i) => {
    const marker = L.circleMarker([v.lat, v.lon], {
      radius: i === 0 ? 11 : 7, color: "#fff", weight: 2,
      fillColor: i === 0 ? "#B5501A" : "#14213D", fillOpacity: 0.95,
    }).bindPopup(popupHtml(v, people)).addTo(state.layers);
    if (i === 0) marker.openPopup();

    const li = document.createElement("li");
    li.innerHTML = `
      <button type="button" class="venue${i === 0 ? " best" : ""}">
        <span class="vname">${i === 0 ? "★ " : `${i + 1}. `}${escapeHtml(v.name || `Unnamed ${KIND_LABEL[v.kind].toLowerCase()}`)}</span>
        <span class="vmeta">${KIND_LABEL[v.kind]} · longest trip ${Math.round(v.worst)} min · gap ${Math.round(v.gap)} min</span>
        <span class="trips">${people.map((p, s) => `<span style="color:${p.color}">${p.label}: ${Math.round(v.mins[s])}′</span>`).join(" ")}</span>
      </button>`;
    li.querySelector("button").addEventListener("click", () => { map.setView([v.lat, v.lon], 17); marker.openPopup(); });
    list.appendChild(li);
  });
  setStatus(`${state.venues.length} places ranked by fairness. ★ = best choice.`);
}

function popupHtml(v, people) {
  const osm = `https://www.openstreetmap.org/${v.id}`;
  return `<b>${escapeHtml(v.name || "Unnamed place")}</b> · ${KIND_LABEL[v.kind]}
    ${v.address ? `<br>${escapeHtml(v.address)}` : ""}${v.hours ? `<br>Hours: ${escapeHtml(v.hours)}` : ""}
    <br>${people.map((p, s) => `${p.label}: ${Math.round(v.mins[s])} min`).join(" · ")}
    <br><a href="${osm}" target="_blank" rel="noopener">View on OpenStreetMap</a>`;
}

// ------------------------------------------------------------------ share link
// The page address keeps the whole search (people, minutes, mode, kinds), so it can be sent to
// friends; opening such a link runs the search again. Example:
//   ?mode=motor_scooter&kinds=cafe,restaurant&p=10.7626,106.6820,20&p=10.7725,106.6980,15
function updateShareLink(people, costing, kinds) {
  const params = new URLSearchParams({ mode: costing, kinds: kinds.join(",") });
  people.forEach((p) => params.append("p", `${p.loc.lat.toFixed(5)},${p.loc.lon.toFixed(5)},${p.minutes}`));
  history.replaceState(null, "", `?${params}`);
  $("share").classList.remove("hidden");
}

async function loadFromLink() {
  const params = new URLSearchParams(location.search);
  const points = params.getAll("p").map((s) => s.split(",").map(Number))
    .filter(([lat, lon, min]) => isFinite(lat) && isFinite(lon) && min >= 5 && min <= 60);
  if (points.length < 2) return false;
  const mode = document.querySelector(`input[name="mode"][value="${params.get("mode")}"]`);
  if (mode) mode.checked = true;
  if (params.get("kinds")) {
    const kinds = params.get("kinds").split(",");
    document.querySelectorAll(".kind").forEach((c) => { c.checked = kinds.includes(c.value); });
  }
  state.people = [];
  points.slice(0, MAX_PEOPLE).forEach(() => addPerson());
  for (const [i, [lat, lon, minutes]] of points.slice(0, MAX_PEOPLE).entries()) {
    setStatus(`Loading shared search: person ${state.people[i].label}...`);
    const name = await reverseGeocode(lat, lon).catch(() => `${lat}, ${lon}`);
    state.people[i].minutes = Math.round(minutes / 5) * 5;
    setLocation(state.people[i], { lat, lon, name });
  }
  await findFairPlace();
  return true;
}

// ------------------------------------------------------------------ weather (optional)
function getKey() {
  try { return localStorage.getItem("owmKey") || ""; } catch { return ""; }
}

async function loadWeather(v) {
  const key = getKey();
  const box = $("weather");
  if (!key) return;
  try {
    const w = await currentWeather(v.lat, v.lon, key);
    const wet = ["Rain", "Drizzle", "Thunderstorm"].includes(w.main);
    box.innerHTML = `<img src="https://openweathermap.org/img/wn/${w.icon}.png" alt="" width="50" height="50">
      <div><b>${Math.round(w.temp)}°C</b>, ${escapeHtml(w.text)} at the ★ place<br>
      <span class="tip">${wet ? "It is raining: pick an indoor place, not a park." : w.feels >= 35 ? "Very hot: an air-conditioned café is a good idea." : "Nice weather to meet."}</span></div>`;
  } catch (err) {
    box.textContent = `Weather unavailable (${err.message}). Check your API key.`;
  }
  box.classList.remove("hidden");
}

// ------------------------------------------------------------------ wiring
$("add-person").addEventListener("click", addPerson);
$("find").addEventListener("click", findFairPlace);
$("locate").addEventListener("click", () => {
  const p = state.people[state.active];
  if (!navigator.geolocation || !p) return setStatus("Your browser cannot share its location.", true);
  setStatus("Getting your location...");
  navigator.geolocation.getCurrentPosition(async (pos) => {
    const { latitude: lat, longitude: lon } = pos.coords;
    const name = await reverseGeocode(lat, lon).catch(() => "My location");
    setLocation(p, { lat, lon, name });
  }, () => setStatus("Location permission denied. Type an address or click the map.", true));
});
$("save-key").addEventListener("click", () => {
  const key = $("owm-key").value.trim();
  try { key ? localStorage.setItem("owmKey", key) : localStorage.removeItem("owmKey"); } catch { /* private mode */ }
  setStatus(key ? "Weather key saved." : "Weather key removed.");
  if (key && state.venues[0]) loadWeather(state.venues[0]);
});
$("owm-key").value = getKey();
$("share").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    setStatus("Link copied. Send it to your friends: it opens this same search.");
  } catch {
    setStatus(`Copy this link: ${location.href}`);
  }
});

// ------------------------------------------------------------------ helpers
function setStatus(text, isError = false) {
  $("status").textContent = text;
  $("status").classList.toggle("error", isError);
}
function shortName(name) { return name.split(",").slice(0, 3).join(",").trim(); }
function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

(async () => {
  if (await loadFromLink()) return;
  addPerson();
  addPerson();
  state.active = 0;
  markActive();
})();
