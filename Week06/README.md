# CS250 - Computational Thinking: Lab 06 Submission

**Class Section:** 25A01  
**Practical Assignment:** Week 06 (Lab 06 - OpenStreetMap API, OpenWeather API)  
**Student Name:** Nguyen Duc Huy  
**Student ID:** 25125014  
**GitHub Profile:** [SpheraXX](https://github.com/SpheraXX)

---

## 1. Submission Folder Structure

```text
Week06/
├── README.md / README.pdf                 # this document (explanation + AI usage)
├── Git Commit Log.md / Git Commit Log.pdf # git history of this lab
└── Exercise01/
    ├── src/
    │   ├── index.html     # page layout
    │   ├── style.css      # styles (desktop + phone)
    │   ├── api.js         # every call to an outside API
    │   └── app.js         # page logic and the fair-place algorithm
    └── screenshots/       # 01-start, 02-result, 03-ranked-list, 04-too-far
```

---

## 2. The Website: FairMeet

### 2.1 Problem

When friends live in different parts of a city, the usual way to choose a meeting place is the **midpoint on the map**. But the midpoint is often unfair: one person may cross a river or a busy road and need twice as long as the others. What matters is **travel time**, not distance.

**FairMeet** finds a place to meet (café, restaurant, library, park, bar) where everyone's trip is as short and as equal as possible. The idea is inspired by the public web app letsjustmeet.app; FairMeet is my own implementation with its own design, built only on free OpenStreetMap services. It also continues the "fair meeting point" topic my group explored in Week 02.

### 2.2 How to use it

1. **Who is coming?** For each person (2 to 6 people), type an address and press Enter, or select the person and click the map, or use "Use my location". Each person sets their own **maximum travel time** with a slider (5 to 60 minutes).
2. **Travel mode:** Walk, Bike, **Motorbike** (default, the most common way to travel in Ho Chi Minh City) or Car.
3. **What kind of place?** Café, Restaurant, Library, Park, Bar, Fast food.
4. Press **Find a fair place**. The map shows:
   - the area each person can reach in their time (one colour per person),
   - the **overlap** of all areas (orange, dashed border),
   - up to 25 places inside the overlap, ranked by fairness; the best one is marked ★.
5. Each result shows every person's travel time (for example `A: 7′ B: 4′ C: 11′`), the longest trip and the gap between the fastest and the slowest person.
6. **Copy link to share this search:** the page address stores the whole search, so friends who open the link see the same result.
7. **Optional weather:** with a personal OpenWeather API key, the page shows the current weather at the ★ place and gives a tip (for example "It is raining: pick an indoor place, not a park").

If the areas do not overlap, the page says **"That's too far"** and suggests which person should get more minutes (screenshot 04).

### 2.3 Screenshots

| Start page | Result: three people, motorbike |
|---|---|
| ![Start](Exercise01/screenshots/01-start.png) | ![Result](Exercise01/screenshots/02-result.png) |

| Ranked list (full panel) | No overlap: "That's too far" |
|---|---|
| ![Ranked list](Exercise01/screenshots/03-ranked-list.png) | ![Too far](Exercise01/screenshots/04-too-far.png) |

---

## 3. How the APIs Are Integrated

All outside calls are in `src/api.js`; `src/app.js` only uses the functions it exports. The page runs entirely in the browser (plain HTML, CSS and JavaScript, no build step and no back-end).

| API | Provider | Used for | Function in `api.js` |
|---|---|---|---|
| **Nominatim** `/search`, `/reverse` | OpenStreetMap | Address → coordinates, and map click → address | `geocode`, `reverseGeocode` |
| **Valhalla** `/isochrone` | FOSSGIS (routing on OpenStreetMap roads) | The area each person can reach in N minutes | `isochrone` |
| **Valhalla** `/sources_to_targets` | FOSSGIS | Real travel time from every person to every candidate place | `travelTimes` |
| **Overpass API** | OpenStreetMap | Cafés, restaurants, libraries, parks, bars near a point | `venuesAround` |
| **OSM tiles** + Leaflet | OpenStreetMap | The map itself | (in `app.js`) |
| **OpenWeather** `/data/2.5/weather` (optional) | OpenWeather | Current weather at the best place | `currentWeather` |

### 3.1 The algorithm (four steps)

```text
 people (address + minutes)
        │  Nominatim: address → (lat, lon)
        ▼
 Step 1  Valhalla isochrone for each person   → one polygon per person
 Step 2  Turf.js intersect all polygons       → overlap (none → "That's too far")
 Step 3  Overpass: venues around the overlap centre, keep those inside the overlap
         → up to 25 candidates (named places first, closest to the centre first)
 Step 4  Valhalla matrix: minutes from every person to every candidate
         → rank by (1) longest trip, in whole minutes, smallest first
                   (2) gap between slowest and fastest person, smallest first
         → fast food is listed but never shown as the ★ place
        ▼
 ranked list + map + share link (+ weather for the ★ place)
```

**Why rank by the longest trip?** It is a *minimax* rule: the meeting is only as good as the worst trip, so the place should make the slowest person's trip as short as possible. Among places with the same longest trip, a smaller gap means the trips are more equal.

**Why intersect isochrones first?** Measuring the travel time to every café in the city would need thousands of route calculations. The overlap removes every place that breaks someone's time budget, so only a few candidates need exact times.

### 3.2 Details that make the integration robust

- **Vietnamese addresses:** Nominatim often misses addresses without accents or with old district names ("District 5" no longer exists after the 2025 administrative merger). `geocode` first searches inside a Ho Chi Minh City bounding box, then retries without "District N", then searches the whole of Vietnam. Example: "227 Nguyen Van Cu, District 5" finds the University of Science.
- **Usage policies of free servers:** Nominatim calls are spaced at least 1.1 s apart (its limit is 1 request per second); isochrones are requested one person at a time; the travel-time matrix is limited to 25 places.
- **Busy servers:** requests that fail with 429, 502, 503 or 504 are retried twice; Overpass falls back to a public mirror; every error message names the service that failed.
- **Privacy:** the OpenWeather key is stored only in the user's browser (`localStorage`), never in the code or the share link. Map data attribution is shown on the map, as OpenStreetMap requires.

---

## 4. How to Run

The page only needs a local web server (opening `index.html` directly with `file://` blocks some browser features).

```bash
cd Week06/Exercise01/src
python -m http.server 8765
```

Then open <http://localhost:8765>. Example share link (three people, motorbike):

```text
http://localhost:8765/?mode=motor_scooter&kinds=cafe,restaurant,library&p=10.76260,106.68200,20&p=10.77250,106.69800,20&p=10.78760,106.70520,25
```

**Known limits:** the free Overpass server is sometimes slow (a search can take up to about 30 seconds); OpenStreetMap data in Vietnam does not always include opening hours or addresses; travel times do not include live traffic.

---

## 5. AI Usage Declaration

- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on November 20, 2026, prompt: "replicate lại web này đc kh https://www.letsjustmeet.app/" (*"can you replicate this website: https://www.letsjustmeet.app/"*), used to plan the website; AI read the public page of letsjustmeet.app, summarised its features, and proposed a plan that re-implements the idea with its own name and design on OpenStreetMap services (Nominatim, Valhalla, Overpass) with optional OpenWeather; student chose the idea, reviewed and approved the plan before any code was kept.
- Claude Code. Claude Opus 5.5, Anthropic, Claude desktop app (Code tab), accessed on November 20, 2026, prompt: "Duyệt, làm đi" (*"Approved, go ahead"*), used to implement and test the website in `Exercise01/src/`; AI checked each API with test requests, wrote the HTML, CSS and JavaScript, ran the page in a browser, fixed the problems found while testing (Vietnamese address search, slow Overpass server, ranking ties), took the screenshots and drafted this README; student reviewed the code and the results, and checked the suggested places on the map.

I can explain every part of the code and how each API is used.
