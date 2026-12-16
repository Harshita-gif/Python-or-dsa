"""
Chandigarh University Location Tracker - Single-File Website & Server
Run with: python cu_tracker_single.py
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import webbrowser
from datetime import datetime

HOST = "127.0.0.1"
PORT = 8000

CU_LOCATIONS = [
    {"code": "GATE-1", "name": "CU Main Gate (NH-05)", "cat": "Gate", "lat": 30.7716, "lon": 76.5784},
    {"code": "BLOCK-A1", "name": "Block A1 (Admin & Engg)", "cat": "Academic", "lat": 30.7702, "lon": 76.5768},
    {"code": "BLOCK-B1", "name": "Block B1 (CSE & IT)", "cat": "Academic", "lat": 30.7692, "lon": 76.5756},
    {"code": "BLOCK-B3", "name": "Block B3 (AIT / Apex)", "cat": "Academic", "lat": 30.7686, "lon": 76.5748},
    {"code": "BLOCK-C1", "name": "Block C1 (Management)", "cat": "Academic", "lat": 30.7681, "lon": 76.5766},
    {"code": "BLOCK-D4", "name": "Block D4 (Law & Sciences)", "cat": "Academic", "lat": 30.7673, "lon": 76.5742},
    {"code": "LIBRARY", "name": "CU Central Library", "cat": "Facility", "lat": 30.7696, "lon": 76.5759},
    {"code": "FOUNTAIN", "name": "Fountain & Food Republic", "cat": "Dining", "lat": 30.7689, "lon": 76.5763},
    {"code": "SPORTS", "name": "CU Sports Complex", "cat": "Sports", "lat": 30.7669, "lon": 76.5772},
    {"code": "ZAKIR", "name": "Zakir Hostel (Boys)", "cat": "Hostel", "lat": 30.7662, "lon": 76.5753},
    {"code": "SUKHNA", "name": "Sukhna Hostel (Girls)", "cat": "Hostel", "lat": 30.7675, "lon": 76.5782},
]

TRACKERS = [
    {"name": "Aarav Sharma", "uid": "24BCS1042", "lat": 30.7692, "lon": 76.5756, "note": "At Block B1 Lab", "time": "Live"},
    {"name": "Priya Verma", "uid": "24MBA2018", "lat": 30.7696, "lon": 76.5759, "note": "CU Central Library", "time": "Live"},
]

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CU Campus Location Tracker</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: "Segoe UI", sans-serif; }
    body { background: #0f172a; color: #f8fafc; }
    header { background: #b71c1c; padding: 14px 20px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    header h1 { font-size: 1.25rem; }
    .btn { border: none; border-radius: 6px; padding: 8px 14px; font-weight: 600; cursor: pointer; background: #1e293b; color: #fff; }
    .btn-red { background: #dc2626; }
    .btn-green { background: #16a34a; }
    .container { display: grid; grid-template-columns: 330px 1fr; gap: 14px; padding: 14px; max-width: 1400px; margin: auto; }
    .card { background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 12px; margin-bottom: 12px; }
    h2 { font-size: 1rem; margin-bottom: 8px; }
    input, select { width: 100%; padding: 8px; margin-bottom: 8px; border-radius: 6px; border: 1px solid #334155; background: #0f172a; color: #fff; }
    #map { height: 440px; border-radius: 8px; }
    .list { max-height: 210px; overflow-y: auto; display: flex; flex-direction: column; gap: 6px; }
    .item { background: #273449; padding: 8px; border-radius: 6px; font-size: 0.85rem; cursor: pointer; }
    .item:hover { outline: 1px solid #ef4444; }
    .info { margin-top: 8px; font-size: 0.88rem; color: #86efac; }
    @media (max-width: 900px) { .container { grid-template-columns: 1fr; } }
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Chandigarh University Location Tracker</h1>
      <small>Gharuan, Mohali (30.7691 N, 76.5759 E)</small>
    </div>
    <div>
      <button class="btn btn-green" onclick="trackGPS()">Track My GPS</button>
      <button class="btn" onclick="simulateWalk()">Simulate Walk</button>
    </div>
  </header>

  <div class="container">
    <div>
      <div class="card">
        <h2>CU Campus Blocks</h2>
        <input id="search" placeholder="Search Block, Library, Hostel..." oninput="renderLocations()" />
        <div id="locList" class="list"></div>
      </div>

      <div class="card">
        <h2>Check-In / Share Location</h2>
        <form onsubmit="submitCheckin(event)">
          <input id="name" placeholder="Your Name" required />
          <input id="uid" placeholder="UID (e.g. 24BCS1001)" />
          <input id="note" placeholder="Status (e.g. At Block B1)" />
          <input id="lat" type="number" step="any" value="30.7691" required />
          <input id="lon" type="number" step="any" value="76.5759" required />
          <button class="btn btn-red" style="width:100%" type="submit">Update Location</button>
        </form>
      </div>
    </div>

    <div>
      <div class="card">
        <div id="map"></div>
        <div id="status" class="info">Click anywhere on the map or select a CU block to measure distance.</div>
      </div>
      <div class="card">
        <h2>Active Campus Trackers</h2>
        <div id="trackerList" class="list"></div>
      </div>
    </div>
  </div>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <script>
    const CU_CENTER = [30.7691, 76.5759];
    let locations = [], trackers = [], userPos = [...CU_CENTER], line = null, simTimer = null;

    const map = L.map("map").setView(CU_CENTER, 17);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19 }).addTo(map);
    const userPin = L.circleMarker(CU_CENTER, { radius: 9, color: "#fff", fillColor: "#22c55e", fillOpacity: 1 }).addTo(map).bindPopup("You");
    const locLayer = L.layerGroup().addTo(map);
    const trkLayer = L.layerGroup().addTo(map);

    map.on("click", e => setUserPos(e.latlng.lat, e.latlng.lng, "Map Pin"));

    function distMeters(a, b) {
      const R = 6371000, r = d => d * Math.PI / 180;
      const dLat = r(b[0] - a[0]), dLon = r(b[1] - a[1]);
      const x = Math.sin(dLat/2)**2 + Math.cos(r(a[0]))*Math.cos(r(b[0]))*Math.sin(dLon/2)**2;
      return 2 * R * Math.atan2(Math.sqrt(x), Math.sqrt(1 - x));
    }

    function setUserPos(lat, lon, label) {
      userPos = [lat, lon];
      document.getElementById("lat").value = lat.toFixed(6);
      document.getElementById("lon").value = lon.toFixed(6);
      userPin.setLatLng(userPos);
      document.getElementById("status").textContent = `Current (${label}): ${lat.toFixed(5)}, ${lon.toFixed(5)}`;
    }

    async function loadData() {
      const res = await fetch("/api/data");
      const data = await res.json();
      locations = data.locations;
      trackers = data.trackers;
      renderLocations();
      renderTrackers();
    }

    function renderLocations() {
      const q = document.getElementById("search").value.toLowerCase();
      locLayer.clearLayers();
      const filtered = locations.filter(l => l.name.toLowerCase().includes(q) || l.code.toLowerCase().includes(q));
      document.getElementById("locList").innerHTML = filtered.map(l =>
        `<div class="item" onclick="goToBlock(${l.lat}, ${l.lon}, '${l.name}')"><b>${l.name}</b><br><small>${l.cat} (${l.code})</small></div>`
      ).join("");
      locations.forEach(l => L.marker([l.lat, l.lon]).bindPopup(`<b>${l.name}</b><br>${l.cat}`).addTo(locLayer));
    }

    function renderTrackers() {
      trkLayer.clearLayers();
      document.getElementById("trackerList").innerHTML = trackers.map(t =>
        `<div class="item" onclick="map.setView([${t.lat}, ${t.lon}], 18)"><b>${t.name}</b> (${t.uid || "CU"}) - ${t.note} <small>[${t.time}]</small></div>`
      ).join("");
      trackers.forEach(t => L.circleMarker([t.lat, t.lon], { radius: 7, color: "#fff", fillColor: "#f59e0b", fillOpacity: 1 })
        .bindPopup(`<b>${t.name}</b><br>${t.note}`).addTo(trkLayer));
    }

    function goToBlock(lat, lon, name) {
      const d = Math.round(distMeters(userPos, [lat, lon]));
      const mins = Math.max(1, Math.round(d / 75));
      if (line) map.removeLayer(line);
      line = L.polyline([userPos, [lat, lon]], { color: "#38bdf8", dashArray: "6,6" }).addTo(map);
      map.setView([lat, lon], 18);
      document.getElementById("status").textContent = `Route to ${name}: ${d} m (~${mins} min walk)`;
    }

    function trackGPS() {
      if (!navigator.geolocation) return alert("Geolocation not supported.");
      navigator.geolocation.getCurrentPosition(p => {
        setUserPos(p.coords.latitude, p.coords.longitude, "Live GPS");
        map.setView(userPos, 18);
      }, () => alert("GPS permission denied. Using CU Center."));
    }

    function simulateWalk() {
      if (simTimer) { clearInterval(simTimer); simTimer = null; return; }
      let i = 0;
      simTimer = setInterval(() => {
        const l = locations[i++ % locations.length];
        setUserPos(l.lat, l.lon, l.code);
        map.panTo([l.lat, l.lon]);
      }, 2000);
    }

    async function submitCheckin(e) {
      e.preventDefault();
      await fetch("/api/checkin", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: document.getElementById("name").value,
          uid: document.getElementById("uid").value,
          note: document.getElementById("note").value,
          lat: parseFloat(document.getElementById("lat").value),
          lon: parseFloat(document.getElementById("lon").value)
        })
      });
      loadData();
    }

    loadData();
  </script>
</body>
</html>
"""


class SingleHandler(BaseHTTPRequestHandler):
    def _send(self, code, body, content_type):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/data":
            return self._send(200, json.dumps({"locations": CU_LOCATIONS, "trackers": TRACKERS}), "application/json")
        return self._send(200, HTML_PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if self.path == "/api/checkin":
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            TRACKERS.insert(0, {
                "name": data.get("name", "Student"),
                "uid": data.get("uid", ""),
                "note": data.get("note", "Checked in"),
                "lat": float(data.get("lat", 30.7691)),
                "lon": float(data.get("lon", 76.5759)),
                "time": datetime.now().strftime("%H:%M:%S"),
            })
            return self._send(200, json.dumps({"ok": True}), "application/json")
        return self._send(404, "{}", "application/json")


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), SingleHandler)
    url = f"http://{HOST}:{PORT}"
    print(f"CU Location Tracker running at {url} (Press Ctrl+C to stop)")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
