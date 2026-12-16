"""
Easy Website Generator for Chandigarh University (CU) Location Tracker.
Run this file directly (`python generate_website.py`) or from `gui_app.py`
to generate `website/index.html`, `website/style.css`, and `website/app.js`.
"""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEBSITE_DIR = os.path.join(BASE_DIR, "website")


def build_html(site_title="CU Campus Location Tracker", subtitle="Chandigarh University, Gharuan (Mohali)"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{site_title}</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <link rel="stylesheet" href="style.css" />
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="cu-badge">CU</div>
      <div>
        <h1>{site_title}</h1>
        <p class="subtitle">{subtitle}</p>
      </div>
    </div>
    <div class="header-actions">
      <span id="gpsStatus" class="status-pill">GPS: Idle</span>
      <button id="btnLocateMe" class="btn btn-primary">Track My Live GPS</button>
      <button id="btnSimulateWalk" class="btn btn-secondary">Simulate Campus Walk</button>
    </div>
  </header>

  <main class="layout">
    <!-- Left Sidebar: Search, Landmarks, and Check-in -->
    <aside class="sidebar">
      <section class="card">
        <h2>Campus Search &amp; Filter</h2>
        <input type="text" id="searchInput" placeholder="Search Block B1, Library, Hostel..." />
        <div class="filter-pills" id="categoryFilters">
          <button class="pill active" data-cat="All">All</button>
          <button class="pill" data-cat="Academic">Academic</button>
          <button class="pill" data-cat="Facility">Facility</button>
          <button class="pill" data-cat="Hostel">Hostel</button>
          <button class="pill" data-cat="Dining">Dining</button>
          <button class="pill" data-cat="Sports">Sports</button>
          <button class="pill" data-cat="Gate">Gate</button>
        </div>
        <div id="locationList" class="list-box"></div>
      </section>

      <section class="card">
        <h2>Share / Check-In Location</h2>
        <form id="checkinForm" class="checkin-form">
          <input type="text" id="personName" placeholder="Your Name (e.g., Rohan)" required />
          <div class="row-2">
            <input type="text" id="personUid" placeholder="UID (e.g., 24BCS1001)" />
            <select id="personRole">
              <option value="Student">Student</option>
              <option value="Faculty">Faculty</option>
              <option value="Shuttle">Shuttle</option>
              <option value="Visitor">Visitor</option>
            </select>
          </div>
          <input type="text" id="statusNote" placeholder="Status (e.g., At Block B1 Lab 204)" />
          <div class="row-2">
            <input type="number" step="any" id="latInput" placeholder="Latitude" required />
            <input type="number" step="any" id="lonInput" placeholder="Longitude" required />
          </div>
          <button type="submit" class="btn btn-primary full-width">Update Live Tracker</button>
        </form>
      </section>
    </aside>

    <!-- Center: Interactive Map + Distance Finder -->
    <section class="map-area">
      <div class="map-toolbar card">
        <div class="coords-readout">
          <strong>Your Position:</strong>
          <span id="currentCoords">30.76910, 76.57590 (CU Center)</span>
          <span id="nearestLandmark" class="nearest-tag">Nearest: CU Central Library</span>
        </div>
        <div class="map-mode-switch">
          <button id="btnModeStreet" class="btn btn-sm active">Street Map</button>
          <button id="btnModeCanvas" class="btn btn-sm">Campus Grid</button>
        </div>
      </div>

      <div class="map-wrapper card">
        <div id="leafletMap"></div>
        <canvas id="campusCanvas" class="hidden"></canvas>
      </div>

      <div class="bottom-panels">
        <section class="card distance-card">
          <h3>Distance &amp; Walk Time Finder</h3>
          <div class="row-2">
            <select id="targetSelect"></select>
            <button id="btnNavigate" class="btn btn-secondary">Calculate Route</button>
          </div>
          <div id="routeResult" class="route-result">
            Select a Chandigarh University block above to calculate walking distance and ETA.
          </div>
        </section>

        <section class="card trackers-card">
          <div class="card-header-row">
            <h3>Active Campus Trackers (<span id="trackerCount">0</span>)</h3>
            <button id="btnRefreshTrackers" class="btn btn-sm">Refresh</button>
          </div>
          <div id="trackerList" class="tracker-list"></div>
        </section>
      </div>
    </section>
  </main>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""


def build_css(accent_color="#C62828"):
    return f"""/* Chandigarh University Campus Location Tracker Styles */
:root {{
  --accent: {accent_color};
  --accent-dark: #8E0000;
  --bg: #0F172A;
  --panel: #1E293B;
  --panel-alt: #273449;
  --text: #F8FAFC;
  --muted: #94A3B8;
  --border: #334155;
  --success: #22C55E;
  --info: #38BDF8;
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
}}

body {{
  background: var(--bg);
  color: var(--text);
  min-height: 100vh;
}}

.topbar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  padding: 14px 22px;
  background: linear-gradient(90deg, #111827, #1E293B);
  border-bottom: 2px solid var(--accent);
}}

.brand {{
  display: flex;
  align-items: center;
  gap: 12px;
}}

.cu-badge {{
  width: 44px;
  height: 44px;
  border-radius: 10px;
  background: var(--accent);
  color: #fff;
  font-weight: 800;
  font-size: 1.15rem;
  display: grid;
  place-items: center;
  box-shadow: 0 4px 12px rgba(198, 40, 40, 0.4);
}}

.topbar h1 {{
  font-size: 1.25rem;
  line-height: 1.2;
}}

.subtitle {{
  font-size: 0.85rem;
  color: var(--muted);
}}

.header-actions {{
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}}

.status-pill {{
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 0.8rem;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  color: var(--info);
}}

.btn {{
  border: none;
  border-radius: 8px;
  padding: 9px 14px;
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.12s ease, opacity 0.15s ease;
}}

.btn:hover {{
  opacity: 0.92;
  transform: translateY(-1px);
}}

.btn-primary {{
  background: var(--accent);
  color: #fff;
}}

.btn-secondary {{
  background: #334155;
  color: #fff;
}}

.btn-sm {{
  padding: 6px 10px;
  font-size: 0.78rem;
  background: var(--panel-alt);
  color: var(--text);
  border: 1px solid var(--border);
}}

.btn-sm.active {{
  background: var(--accent);
  border-color: var(--accent);
}}

.full-width {{
  width: 100%;
}}

.layout {{
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: 16px;
  padding: 16px;
  max-width: 1520px;
  margin: 0 auto;
}}

.card {{
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px;
}}

.sidebar {{
  display: flex;
  flex-direction: column;
  gap: 16px;
}}

.sidebar h2, .bottom-panels h3 {{
  font-size: 1rem;
  margin-bottom: 10px;
  color: #fff;
}}

input, select {{
  width: 100%;
  padding: 9px 11px;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: #0F172A;
  color: var(--text);
  font-size: 0.88rem;
  margin-bottom: 8px;
}}

input:focus, select:focus {{
  outline: 2px solid var(--accent);
  border-color: transparent;
}}

.row-2 {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}}

.filter-pills {{
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 10px;
}}

.pill {{
  background: var(--panel-alt);
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 0.75rem;
  cursor: pointer;
}}

.pill.active {{
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
}}

.list-box {{
  max-height: 290px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}

.loc-item {{
  background: var(--panel-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 9px 11px;
  cursor: pointer;
  transition: border-color 0.15s;
}}

.loc-item:hover {{
  border-color: var(--accent);
}}

.loc-item-title {{
  font-weight: 600;
  font-size: 0.88rem;
  display: flex;
  justify-content: space-between;
  gap: 6px;
}}

.badge {{
  font-size: 0.7rem;
  padding: 2px 7px;
  border-radius: 999px;
  background: rgba(56, 189, 248, 0.15);
  color: var(--info);
}}

.loc-item-desc {{
  font-size: 0.76rem;
  color: var(--muted);
  margin-top: 3px;
}}

.map-area {{
  display: flex;
  flex-direction: column;
  gap: 14px;
}}

.map-toolbar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}}

.coords-readout {{
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  font-size: 0.88rem;
}}

.nearest-tag {{
  background: rgba(34, 197, 94, 0.15);
  color: var(--success);
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
}}

.map-wrapper {{
  padding: 6px;
  height: 430px;
  position: relative;
}}

#leafletMap, #campusCanvas {{
  width: 100%;
  height: 100%;
  border-radius: 8px;
}}

#campusCanvas {{
  background: #0B1220;
  display: block;
}}

.hidden {{
  display: none !important;
}}

.bottom-panels {{
  display: grid;
  grid-template-columns: 1fr 1.3fr;
  gap: 14px;
}}

.route-result {{
  margin-top: 8px;
  padding: 10px;
  background: var(--panel-alt);
  border-radius: 8px;
  font-size: 0.86rem;
  line-height: 1.5;
  color: #E2E8F0;
}}

.card-header-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}}

.tracker-list {{
  max-height: 190px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}}

.tracker-row {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  background: var(--panel-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 11px;
  font-size: 0.82rem;
}}

.tracker-meta {{
  color: var(--muted);
  font-size: 0.75rem;
}}

.tracker-actions {{
  display: flex;
  gap: 6px;
}}

@media (max-width: 960px) {{
  .layout {{
    grid-template-columns: 1fr;
  }}
  .bottom-panels {{
    grid-template-columns: 1fr;
  }}
}}
"""


def build_js(center_lat=30.7691, center_lon=76.5759):
    return f"""// Chandigarh University Campus Location Tracker Frontend Logic
const CU_CENTER = {{ lat: {center_lat}, lon: {center_lon} }};

let locations = [];
let trackers = [];
let selectedCategory = "All";
let userPos = {{ lat: CU_CENTER.lat, lon: CU_CENTER.lon }};
let watchId = null;
let simTimer = null;
let mapMode = "street"; // "street" or "canvas"

// Leaflet state (if loaded online)
let map = null;
let userMarker = null;
let routeLine = null;
let locationLayer = null;
let trackerLayer = null;

// ---------------- Utility Functions ----------------
function haversineMeters(lat1, lon1, lat2, lon2) {{
  const R = 6371000;
  const toRad = (deg) => (deg * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}}

function formatDistance(meters) {{
  if (meters < 1000) return `${{Math.round(meters)}} m`;
  return `${{(meters / 1000).toFixed(2)}} km`;
}}

function findNearestLocation(lat, lon) {{
  if (!locations.length) return null;
  let best = locations[0];
  let bestDist = haversineMeters(lat, lon, best.lat, best.lon);
  for (const loc of locations) {{
    const d = haversineMeters(lat, lon, loc.lat, loc.lon);
    if (d < bestDist) {{
      best = loc;
      bestDist = d;
    }}
  }}
  return {{ location: best, distance: bestDist }};
}}

// ---------------- Map Initialization ----------------
function initMap() {{
  if (typeof L === "undefined") {{
    setMapMode("canvas");
    return;
  }}
  map = L.map("leafletMap").setView([CU_CENTER.lat, CU_CENTER.lon], 17);
  const tiles = L.tileLayer("https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png", {{
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap contributors"
  }});
  tiles.on("tileerror", () => {{
    // Switch gracefully to built-in CU Campus Grid if offline
    if (mapMode === "street") setMapMode("canvas");
  }});
  tiles.addTo(map);

  locationLayer = L.layerGroup().addTo(map);
  trackerLayer = L.layerGroup().addTo(map);
  userMarker = L.circleMarker([userPos.lat, userPos.lon], {{
    radius: 9,
    color: "#ffffff",
    weight: 2,
    fillColor: "#22C55E",
    fillOpacity: 1
  }}).addTo(map).bindPopup("<b>Your Current Position</b>");

  map.on("click", (e) => {{
    updateUserPosition(e.latlng.lat, e.latlng.lng, "Map Pin");
  }});
}}

function setMapMode(mode) {{
  mapMode = mode;
  const leafletEl = document.getElementById("leafletMap");
  const canvasEl = document.getElementById("campusCanvas");
  const btnStreet = document.getElementById("btnModeStreet");
  const btnCanvas = document.getElementById("btnModeCanvas");

  if (mode === "canvas" || typeof L === "undefined") {{
    leafletEl.classList.add("hidden");
    canvasEl.classList.remove("hidden");
    btnCanvas.classList.add("active");
    btnStreet.classList.remove("active");
    drawCampusCanvas();
  }} else {{
    canvasEl.classList.add("hidden");
    leafletEl.classList.remove("hidden");
    btnStreet.classList.add("active");
    btnCanvas.classList.remove("active");
    if (map) map.invalidateSize();
  }}
}}

// Built-in offline CU Campus Canvas Map
function drawCampusCanvas() {{
  const canvas = document.getElementById("campusCanvas");
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = Math.max(400, rect.width - 12);
  canvas.height = Math.max(300, rect.height - 12);
  const ctx = canvas.getContext("2d");

  const minLat = 30.7652, maxLat = 30.7724;
  const minLon = 76.5732, maxLon = 76.5794;
  const toXY = (lat, lon) => {{
    const x = ((lon - minLon) / (maxLon - minLon)) * (canvas.width - 80) + 40;
    const y = canvas.height - (((lat - minLat) / (maxLat - minLat)) * (canvas.height - 70) + 35);
    return {{ x, y }};
  }};

  ctx.fillStyle = "#0B1220";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Grid lines
  ctx.strokeStyle = "#1E293B";
  ctx.lineWidth = 1;
  for (let gx = 40; gx < canvas.width; gx += 60) {{
    ctx.beginPath(); ctx.moveTo(gx, 0); ctx.lineTo(gx, canvas.height); ctx.stroke();
  }}
  for (let gy = 35; gy < canvas.height; gy += 60) {{
    ctx.beginPath(); ctx.moveTo(0, gy); ctx.lineTo(canvas.width, gy); ctx.stroke();
  }}

  // Campus boundary label
  ctx.fillStyle = "#475569";
  ctx.font = "12px Segoe UI";
  ctx.fillText("Chandigarh University Campus Grid (Gharuan, NH-05)", 14, 20);

  // Route line if selected
  const targetCode = document.getElementById("targetSelect").value;
  const targetLoc = locations.find((l) => l.code === targetCode);
  if (targetLoc) {{
    const p1 = toXY(userPos.lat, userPos.lon);
    const p2 = toXY(targetLoc.lat, targetLoc.lon);
    ctx.strokeStyle = "#38BDF8";
    ctx.lineWidth = 2.5;
    ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.stroke();
    ctx.setLineDash([]);
  }}

  // Landmarks
  for (const loc of locations) {{
    const {{ x, y }} = toXY(loc.lat, loc.lon);
    ctx.fillStyle = "#C62828";
    ctx.beginPath();
    ctx.arc(x, y, 7, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#F8FAFC";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#E2E8F0";
    ctx.font = "11px Segoe UI";
    ctx.fillText(loc.code, x + 10, y + 4);
  }}

  // Active Trackers
  for (const t of trackers) {{
    const {{ x, y }} = toXY(t.lat, t.lon);
    ctx.fillStyle = "#F59E0B";
    ctx.beginPath();
    ctx.arc(x, y, 6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#FDE68A";
    ctx.font = "10px Segoe UI";
    ctx.fillText(t.person_name, x + 8, y - 6);
  }}

  // User position
  const u = toXY(userPos.lat, userPos.lon);
  ctx.fillStyle = "#22C55E";
  ctx.beginPath();
  ctx.arc(u.x, u.y, 9, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#FFFFFF";
  ctx.lineWidth = 2;
  ctx.stroke();
  ctx.fillStyle = "#86EFAC";
  ctx.font = "bold 11px Segoe UI";
  ctx.fillText("YOU", u.x + 11, u.y + 4);
}}

// ---------------- API Calls & Rendering ----------------
async function loadLocations() {{
  const res = await fetch("/api/locations");
  const data = await res.json();
  locations = data.locations || [];
  renderLocations();
  populateTargetSelect();
  renderMapMarkers();
  updateUserPosition(userPos.lat, userPos.lon, "CU Center");
}}

async function loadTrackers() {{
  const res = await fetch("/api/trackers");
  const data = await res.json();
  trackers = data.trackers || [];
  renderTrackers();
  renderMapMarkers();
  if (mapMode === "canvas") drawCampusCanvas();
}}

function renderLocations() {{
  const query = document.getElementById("searchInput").value.trim().toLowerCase();
  const listEl = document.getElementById("locationList");
  const filtered = locations.filter((loc) => {{
    const catOk = selectedCategory === "All" || loc.category === selectedCategory;
    const textOk =
      !query ||
      loc.name.toLowerCase().includes(query) ||
      loc.code.toLowerCase().includes(query) ||
      loc.description.toLowerCase().includes(query);
    return catOk && textOk;
  }});

  listEl.innerHTML = filtered
    .map(
      (loc) => `
      <div class="loc-item" onclick="focusLocation('${{loc.code}}')">
        <div class="loc-item-title">
          <span>${{loc.name}}</span>
          <span class="badge">${{loc.category}}</span>
        </div>
        <div class="loc-item-desc">${{loc.description}}</div>
      </div>`
    )
    .join("");
}}

function populateTargetSelect() {{
  const select = document.getElementById("targetSelect");
  select.innerHTML = locations
    .map((loc) => `<option value="${{loc.code}}">${{loc.name}} (${{loc.code}})</option>`)
    .join("");
}}

function renderTrackers() {{
  document.getElementById("trackerCount").textContent = trackers.length;
  const el = document.getElementById("trackerList");
  el.innerHTML = trackers
    .map(
      (t) => `
      <div class="tracker-row">
        <div>
          <strong>${{t.person_name}}</strong> <span class="badge">${{t.role}}</span>
          <div class="tracker-meta">${{t.uid ? t.uid + " | " : ""}}${{t.nearest_place}}</div>
          <div class="tracker-meta">${{t.status_note || "Checked in"}} &bull; ${{t.updated_at}}</div>
        </div>
        <div class="tracker-actions">
          <button class="btn btn-sm" onclick="focusCoords(${{t.lat}}, ${{t.lon}})">Locate</button>
          <button class="btn btn-sm" onclick="deleteTracker(${{t.id}})">Remove</button>
        </div>
      </div>`
    )
    .join("");
}}

function renderMapMarkers() {{
  if (map && locationLayer && trackerLayer) {{
    locationLayer.clearLayers();
    trackerLayer.clearLayers();

    for (const loc of locations) {{
      L.marker([loc.lat, loc.lon])
        .bindPopup(`<b>${{loc.name}}</b><br><small>${{loc.category}} | ${{loc.code}}</small><br>${{loc.description}}`)
        .addTo(locationLayer);
    }}

    for (const t of trackers) {{
      L.circleMarker([t.lat, t.lon], {{
        radius: 7,
        color: "#fff",
        weight: 1.5,
        fillColor: "#F59E0B",
        fillOpacity: 0.95
      }})
        .bindPopup(`<b>${{t.person_name}}</b> (${{t.role}})<br>${{t.nearest_place}}<br><i>${{t.status_note}}</i>`)
        .addTo(trackerLayer);
    }}
  }}
  if (mapMode === "canvas") drawCampusCanvas();
}}

// ---------------- Tracking & Actions ----------------
function updateUserPosition(lat, lon, sourceLabel = "GPS") {{
  userPos = {{ lat, lon }};
  document.getElementById("latInput").value = lat.toFixed(6);
  document.getElementById("lonInput").value = lon.toFixed(6);
  document.getElementById("currentCoords").textContent = `${{lat.toFixed(5)}}, ${{lon.toFixed(5)}} (${{sourceLabel}})`;

  const nearest = findNearestLocation(lat, lon);
  if (nearest) {{
    document.getElementById("nearestLandmark").textContent =
      `Nearest: ${{nearest.location.name}} (${{formatDistance(nearest.distance)}})`;
  }}

  if (userMarker && map) {{
    userMarker.setLatLng([lat, lon]);
  }}
  if (mapMode === "canvas") drawCampusCanvas();
}}

window.focusLocation = function (code) {{
  const loc = locations.find((l) => l.code === code);
  if (!loc) return;
  document.getElementById("targetSelect").value = code;
  focusCoords(loc.lat, loc.lon);
  calculateRoute();
}};

window.focusCoords = function (lat, lon) {{
  if (map && mapMode === "street") {{
    map.setView([lat, lon], 18);
  }}
}};

window.deleteTracker = async function (id) {{
  await fetch(`/api/trackers/${{id}}`, {{ method: "DELETE" }});
  await loadTrackers();
}};

function calculateRoute() {{
  const code = document.getElementById("targetSelect").value;
  const target = locations.find((l) => l.code === code);
  if (!target) return;

  const meters = haversineMeters(userPos.lat, userPos.lon, target.lat, target.lon);
  const walkMinutes = Math.max(1, Math.round(meters / 75)); // ~4.5 km/h campus walking speed
  document.getElementById("routeResult").innerHTML = `
    <strong>Destination:</strong> ${{target.name}}<br>
    <strong>Straight-line Distance:</strong> ${{formatDistance(meters)}} &bull;
    <strong>Est. Walking Time:</strong> ~${{walkMinutes}} min
  `;

  if (map) {{
    if (routeLine) map.removeLayer(routeLine);
    routeLine = L.polyline([[userPos.lat, userPos.lon], [target.lat, target.lon]], {{
      color: "#38BDF8",
      weight: 4,
      dashArray: "6, 6"
    }}).addTo(map);
    map.fitBounds(routeLine.getBounds(), {{ padding: [40, 40] }});
  }}
  if (mapMode === "canvas") drawCampusCanvas();
}}

function startLiveGPS() {{
  const pill = document.getElementById("gpsStatus");
  if (!navigator.geolocation) {{
    pill.textContent = "GPS: Not supported";
    return;
  }}
  if (watchId !== null) {{
    navigator.geolocation.clearWatch(watchId);
    watchId = null;
    pill.textContent = "GPS: Paused";
    document.getElementById("btnLocateMe").textContent = "Track My Live GPS";
    return;
  }}

  pill.textContent = "GPS: Locating...";
  document.getElementById("btnLocateMe").textContent = "Stop GPS Tracking";
  watchId = navigator.geolocation.watchPosition(
    (pos) => {{
      pill.textContent = `GPS: Live (\u00b1${{Math.round(pos.coords.accuracy)}}m)`;
      updateUserPosition(pos.coords.latitude, pos.coords.longitude, "Live GPS");
      focusCoords(pos.coords.latitude, pos.coords.longitude);
    }},
    () => {{
      pill.textContent = "GPS: Permission denied (using CU Center)";
      document.getElementById("btnLocateMe").textContent = "Track My Live GPS";
      watchId = null;
    }},
    {{ enableHighAccuracy: true, maximumAge: 5000, timeout: 10000 }}
  );
}}

function toggleWalkSimulation() {{
  const btn = document.getElementById("btnSimulateWalk");
  const pill = document.getElementById("gpsStatus");
  if (simTimer) {{
    clearInterval(simTimer);
    simTimer = null;
    btn.textContent = "Simulate Campus Walk";
    pill.textContent = "GPS: Idle";
    return;
  }}
  if (!locations.length) return;
  let idx = 0;
  btn.textContent = "Stop Walk Simulation";
  pill.textContent = "GPS: Simulated Walk";
  simTimer = setInterval(() => {{
    const loc = locations[idx % locations.length];
    updateUserPosition(loc.lat, loc.lon, `Walk -> ${{loc.code}}`);
    focusCoords(loc.lat, loc.lon);
    idx++;
  }}, 2200);
}}

// ---------------- Event Listeners ----------------
document.addEventListener("DOMContentLoaded", async () => {{
  initMap();
  await loadLocations();
  await loadTrackers();

  document.getElementById("searchInput").addEventListener("input", renderLocations);
  document.getElementById("categoryFilters").addEventListener("click", (e) => {{
    if (!e.target.classList.contains("pill")) return;
    document.querySelectorAll("#categoryFilters .pill").forEach((p) => p.classList.remove("active"));
    e.target.classList.add("active");
    selectedCategory = e.target.dataset.cat;
    renderLocations();
  }});

  document.getElementById("btnLocateMe").addEventListener("click", startLiveGPS);
  document.getElementById("btnSimulateWalk").addEventListener("click", toggleWalkSimulation);
  document.getElementById("btnNavigate").addEventListener("click", calculateRoute);
  document.getElementById("btnRefreshTrackers").addEventListener("click", loadTrackers);
  document.getElementById("btnModeStreet").addEventListener("click", () => setMapMode("street"));
  document.getElementById("btnModeCanvas").addEventListener("click", () => setMapMode("canvas"));

  document.getElementById("checkinForm").addEventListener("submit", async (e) => {{
    e.preventDefault();
    const payload = {{
      person_name: document.getElementById("personName").value.trim(),
      uid: document.getElementById("personUid").value.trim(),
      role: document.getElementById("personRole").value,
      status_note: document.getElementById("statusNote").value.trim(),
      lat: parseFloat(document.getElementById("latInput").value),
      lon: parseFloat(document.getElementById("lonInput").value)
    }};
    const res = await fetch("/api/checkin", {{
      method: "POST",
      headers: {{ "Content-Type": "application/json" }},
      body: JSON.stringify(payload)
    }});
    if (res.ok) {{
      document.getElementById("statusNote").value = "";
      await loadTrackers();
    }}
  }});
}});
"""


def generate_website(
    output_dir=WEBSITE_DIR,
    site_title="CU Campus Location Tracker",
    subtitle="Chandigarh University, Gharuan (Mohali)",
    accent_color="#C62828",
    center_lat=30.7691,
    center_lon=76.5759,
):
    """Generate HTML, CSS, and JS files into `output_dir`."""
    os.makedirs(output_dir, exist_ok=True)
    files = {
        "index.html": build_html(site_title=site_title, subtitle=subtitle),
        "style.css": build_css(accent_color=accent_color),
        "app.js": build_js(center_lat=center_lat, center_lon=center_lon),
    }
    created = []
    for filename, content in files.items():
        path = os.path.join(output_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        created.append(path)
    return created


if __name__ == "__main__":
    paths = generate_website()
    print("Website generated successfully:")
    for p in paths:
        print(" -", p)
