"""
Chandigarh University (CU) Campus Location Tracker - Python Backend Server
Uses only Python standard library (http.server, sqlite3, json) so no pip install is required.
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
import sqlite3
from datetime import datetime
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEBSITE_DIR = os.path.join(BASE_DIR, "website")
DB_PATH = os.path.join(BASE_DIR, "cu_tracker.db")

# Default Chandigarh University (Gharuan, Mohali) campus landmarks
# Center approx: 30.7691 N, 76.5759 E
DEFAULT_CU_LOCATIONS = [
    {
        "code": "GATE-1",
        "name": "CU Main Gate (NH-05)",
        "category": "Gate",
        "lat": 30.7716,
        "lon": 76.5784,
        "description": "Primary university entrance on Chandigarh-Ludhiana Highway (NH-05)."
    },
    {
        "code": "BLOCK-A1",
        "name": "Academic Block A1 (Admin & Engineering)",
        "category": "Academic",
        "lat": 30.7702,
        "lon": 76.5768,
        "description": "Admissions, Admin offices, and core engineering classrooms."
    },
    {
        "code": "BLOCK-B1",
        "name": "Academic Block B1 (CSE & IT)",
        "category": "Academic",
        "lat": 30.7692,
        "lon": 76.5756,
        "description": "Computer Science & Engineering labs, seminar halls, and faculty cabins."
    },
    {
        "code": "BLOCK-B3",
        "name": "Academic Block B3 (AIT / Apex)",
        "category": "Academic",
        "lat": 30.7686,
        "lon": 76.5748,
        "description": "Apex Institute of Technology, IBM/Microsoft innovation labs."
    },
    {
        "code": "BLOCK-C1",
        "name": "Academic Block C1 (Management & BBA)",
        "category": "Academic",
        "lat": 30.7681,
        "lon": 76.5766,
        "description": "University School of Business and lecture theatres."
    },
    {
        "code": "BLOCK-D4",
        "name": "Academic Block D4 (Law & Sciences)",
        "category": "Academic",
        "lat": 30.7673,
        "lon": 76.5742,
        "description": "University Institute of Legal Studies and Basic Sciences."
    },
    {
        "code": "LIBRARY",
        "name": "CU Central Library",
        "category": "Facility",
        "lat": 30.7696,
        "lon": 76.5759,
        "description": "24/7 reading halls, digital library, and quiet study zones."
    },
    {
        "code": "FOUNTAIN",
        "name": "Fountain Area & Food Republic",
        "category": "Dining",
        "lat": 30.7689,
        "lon": 76.5763,
        "description": "Central student plaza, cafes, and multi-cuisine food court."
    },
    {
        "code": "AUDI",
        "name": "CU Main Auditorium",
        "category": "Facility",
        "lat": 30.7699,
        "lon": 76.5750,
        "description": "Cultural events, tech fests, convocations, and guest lectures."
    },
    {
        "code": "SPORTS",
        "name": "CU Sports Complex & Ground",
        "category": "Sports",
        "lat": 30.7669,
        "lon": 76.5772,
        "description": "Cricket/football ground, basketball courts, and indoor gym."
    },
    {
        "code": "HOSTEL-ZAKIR",
        "name": "Zakir Hostel Complex (Boys)",
        "category": "Hostel",
        "lat": 30.7662,
        "lon": 76.5753,
        "description": "Boys residential hostel blocks A-D with mess and night canteen."
    },
    {
        "code": "HOSTEL-SUKHNA",
        "name": "Sukhna / Tagore Hostel (Girls)",
        "category": "Hostel",
        "lat": 30.7675,
        "lon": 76.5782,
        "description": "Girls residential hostels with reading room and medical desk."
    },
    {
        "code": "MEDICAL",
        "name": "CU Medical Dispensary",
        "category": "Facility",
        "lat": 30.7684,
        "lon": 76.5776,
        "description": "24/7 campus clinic and ambulance bay."
    }
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize SQLite tables and seed default Chandigarh University campus locations."""
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                description TEXT DEFAULT ''
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS trackers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT NOT NULL,
                uid TEXT DEFAULT '',
                role TEXT DEFAULT 'Student',
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                nearest_place TEXT DEFAULT '',
                status_note TEXT DEFAULT '',
                updated_at TEXT NOT NULL
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM locations").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO locations (code, name, category, lat, lon, description) VALUES (?, ?, ?, ?, ?, ?)",
                [(loc["code"], loc["name"], loc["category"], loc["lat"], loc["lon"], loc["description"]) for loc in DEFAULT_CU_LOCATIONS],
            )
        tracker_count = conn.execute("SELECT COUNT(*) FROM trackers").fetchone()[0]
        if tracker_count == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            demo_trackers = [
                ("Aarav Sharma", "24BCS1042", "Student", 30.7692, 76.5756, "Academic Block B1 (CSE & IT)", "In Java Lab 302", now),
                ("Priya Verma", "24MBA2018", "Student", 30.7696, 76.5759, "CU Central Library", "Studying for mid-sems", now),
                ("Dr. R. K. Singh", "FAC-119", "Faculty", 30.7686, 76.5748, "Academic Block B3 (AIT / Apex)", "Available in Cabin 12", now),
                ("Campus Shuttle #2", "BUS-02", "Shuttle", 30.7708, 76.5775, "CU Main Gate (NH-05)", "Heading toward Block B1", now),
            ]
            conn.executemany(
                "INSERT INTO trackers (person_name, uid, role, lat, lon, nearest_place, status_note, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                demo_trackers,
            )
        conn.commit()


def haversine_meters(lat1, lon1, lat2, lon2):
    """Calculate distance in meters between two GPS coordinates."""
    r = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def find_nearest_location(lat, lon):
    with get_db() as conn:
        rows = conn.execute("SELECT name, lat, lon FROM locations").fetchall()
    if not rows:
        return "CU Campus"
    nearest = min(rows, key=lambda row: haversine_meters(lat, lon, row["lat"], row["lon"]))
    dist = int(haversine_meters(lat, lon, nearest["lat"], nearest["lon"]))
    return f"{nearest['name']} (~{dist} m)"


class TrackerRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WEBSITE_DIR, **kwargs)

    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/locations":
            with get_db() as conn:
                rows = [dict(r) for r in conn.execute("SELECT * FROM locations ORDER BY category, name").fetchall()]
            return self._send_json(200, {"locations": rows})

        if parsed.path == "/api/trackers":
            with get_db() as conn:
                rows = [dict(r) for r in conn.execute("SELECT * FROM trackers ORDER BY id DESC").fetchall()]
            return self._send_json(200, {"trackers": rows})

        if parsed.path == "/api/health":
            return self._send_json(200, {"status": "ok", "campus": "Chandigarh University"})

        if parsed.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        try:
            data = self._read_json_body()
        except Exception:
            return self._send_json(400, {"error": "Invalid JSON body"})

        if parsed.path == "/api/checkin":
            name = str(data.get("person_name", "")).strip()
            if not name:
                return self._send_json(400, {"error": "person_name is required"})
            try:
                lat = float(data["lat"])
                lon = float(data["lon"])
            except (KeyError, TypeError, ValueError):
                return self._send_json(400, {"error": "Valid lat and lon are required"})

            uid = str(data.get("uid", "")).strip()
            role = str(data.get("role", "Student")).strip() or "Student"
            status_note = str(data.get("status_note", "")).strip()
            nearest = find_nearest_location(lat, lon)
            updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            with get_db() as conn:
                existing = conn.execute(
                    "SELECT id FROM trackers WHERE lower(person_name) = lower(?) AND lower(uid) = lower(?)",
                    (name, uid),
                ).fetchone()
                if existing:
                    conn.execute(
                        """
                        UPDATE trackers
                        SET role = ?, lat = ?, lon = ?, nearest_place = ?, status_note = ?, updated_at = ?
                        WHERE id = ?
                        """,
                        (role, lat, lon, nearest, status_note, updated_at, existing["id"]),
                    )
                    tracker_id = existing["id"]
                else:
                    cur = conn.execute(
                        """
                        INSERT INTO trackers (person_name, uid, role, lat, lon, nearest_place, status_note, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (name, uid, role, lat, lon, nearest, status_note, updated_at),
                    )
                    tracker_id = cur.lastrowid
                conn.commit()
                row = dict(conn.execute("SELECT * FROM trackers WHERE id = ?", (tracker_id,)).fetchone())
            return self._send_json(200, {"tracker": row})

        if parsed.path == "/api/locations":
            code = str(data.get("code", "")).strip().upper()
            name = str(data.get("name", "")).strip()
            category = str(data.get("category", "Facility")).strip() or "Facility"
            description = str(data.get("description", "")).strip()
            try:
                lat = float(data["lat"])
                lon = float(data["lon"])
            except (KeyError, TypeError, ValueError):
                return self._send_json(400, {"error": "Valid lat and lon are required"})
            if not code or not name:
                return self._send_json(400, {"error": "code and name are required"})

            with get_db() as conn:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO locations (code, name, category, lat, lon, description)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (code, name, category, lat, lon, description),
                )
                conn.commit()
            return self._send_json(200, {"message": "Location saved", "code": code})

        return self._send_json(404, {"error": "Unknown endpoint"})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/trackers/"):
            raw_id = parsed.path.split("/")[-1]
            if not raw_id.isdigit():
                return self._send_json(400, {"error": "Invalid tracker ID"})
            with get_db() as conn:
                conn.execute("DELETE FROM trackers WHERE id = ?", (int(raw_id),))
                conn.commit()
            return self._send_json(200, {"deleted": int(raw_id)})
        return self._send_json(404, {"error": "Unknown endpoint"})

    def log_message(self, format, *args):
        # Clean single-line console log
        print(f"[CU-Tracker] {self.address_string()} - {format % args}")


def create_server(host="127.0.0.1", port=8000):
    init_db()
    os.makedirs(WEBSITE_DIR, exist_ok=True)
    return ThreadingHTTPServer((host, port), TrackerRequestHandler)


if __name__ == "__main__":
    host = "127.0.0.1"
    port = 8000
    server = create_server(host, port)
    print(f"CU Location Tracker running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
