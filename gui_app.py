"""
Chandigarh University (CU) Location Tracker - Python Tkinter GUI
Lets you generate the HTML/CSS/JS website, start/stop the Python web server,
open the site in your browser, add CU campus landmarks, and monitor live trackers.
"""

import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

from generate_website import generate_website
from server import create_server, get_db, init_db


class CULocationTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("CU Location Tracker - Website Generator & Control GUI")
        self.root.geometry("920x640")
        self.root.configure(bg="#0F172A")

        self.httpd = None
        self.server_thread = None

        init_db()
        self._build_styles()
        self._build_ui()
        self.refresh_trackers()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#1E293B", foreground="#F8FAFC", fieldbackground="#1E293B", rowheight=26)
        style.configure("Treeview.Heading", background="#334155", foreground="#FFFFFF", font=("Segoe UI", 9, "bold"))

    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#B71C1C", padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Chandigarh University Location Tracker — Website Generator & GUI",
            bg="#B71C1C",
            fg="#FFFFFF",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")
        tk.Label(
            header,
            text="Generate HTML/CSS/JS website, run Python server, and manage live campus check-ins.",
            bg="#B71C1C",
            fg="#FEE2E2",
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        main = tk.Frame(self.root, bg="#0F172A", padx=14, pady=12)
        main.pack(fill="both", expand=True)

        # Top row: Website Generator + Server Controls
        top_row = tk.Frame(main, bg="#0F172A")
        top_row.pack(fill="x", pady=(0, 10))

        # Left card: Website Generator
        gen_frame = tk.LabelFrame(
            top_row,
            text=" 1. Website Generator (HTML / CSS / JS) ",
            bg="#1E293B",
            fg="#F8FAFC",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
        )
        gen_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.title_var = tk.StringVar(value="CU Campus Location Tracker")
        self.subtitle_var = tk.StringVar(value="Chandigarh University, Gharuan (Mohali)")
        self.accent_var = tk.StringVar(value="#C62828")
        self.port_var = tk.StringVar(value="8000")

        self._labeled_entry(gen_frame, "Website Title:", self.title_var, 0)
        self._labeled_entry(gen_frame, "Subtitle:", self.subtitle_var, 1)
        self._labeled_entry(gen_frame, "Theme Color (Hex):", self.accent_var, 2)
        self._labeled_entry(gen_frame, "Server Port:", self.port_var, 3)

        btn_gen = tk.Button(
            gen_frame,
            text="Generate Website Files",
            command=self.handle_generate,
            bg="#2563EB",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
        )
        btn_gen.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        # Right card: Server & Browser Controls + Add Landmark
        srv_frame = tk.LabelFrame(
            top_row,
            text=" 2. Server & Add CU Landmark ",
            bg="#1E293B",
            fg="#F8FAFC",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=10,
        )
        srv_frame.pack(side="left", fill="both", expand=True, padx=(8, 0))

        self.status_label = tk.Label(
            srv_frame,
            text="Server Status: Stopped",
            bg="#1E293B",
            fg="#FBBF24",
            font=("Segoe UI", 10, "bold"),
        )
        self.status_label.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        tk.Button(
            srv_frame,
            text="Start Server",
            command=self.start_server,
            bg="#16A34A",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
        ).grid(row=1, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            srv_frame,
            text="Stop Server",
            command=self.stop_server,
            bg="#DC2626",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
        ).grid(row=1, column=1, sticky="ew", padx=4)

        tk.Button(
            srv_frame,
            text="Open Website",
            command=self.open_website,
            bg="#0284C7",
            fg="#FFFFFF",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
        ).grid(row=1, column=2, sticky="ew", padx=(4, 0))

        # Quick Add CU Location inside the right card
        tk.Label(srv_frame, text="Quick Add CU Block/Place:", bg="#1E293B", fg="#94A3B8", font=("Segoe UI", 8, "bold")).grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(12, 4)
        )
        self.loc_code_var = tk.StringVar(value="BLOCK-D6")
        self.loc_name_var = tk.StringVar(value="Academic Block D6")
        self.loc_lat_var = tk.StringVar(value="30.7678")
        self.loc_lon_var = tk.StringVar(value="76.5749")

        tk.Entry(srv_frame, textvariable=self.loc_code_var, width=12, bg="#0F172A", fg="#fff", insertbackground="#fff").grid(
            row=3, column=0, sticky="ew", padx=(0, 4)
        )
        tk.Entry(srv_frame, textvariable=self.loc_name_var, width=22, bg="#0F172A", fg="#fff", insertbackground="#fff").grid(
            row=3, column=1, columnspan=2, sticky="ew"
        )
        tk.Entry(srv_frame, textvariable=self.loc_lat_var, width=12, bg="#0F172A", fg="#fff", insertbackground="#fff").grid(
            row=4, column=0, sticky="ew", padx=(0, 4), pady=(6, 0)
        )
        tk.Entry(srv_frame, textvariable=self.loc_lon_var, width=12, bg="#0F172A", fg="#fff", insertbackground="#fff").grid(
            row=4, column=1, sticky="ew", padx=4, pady=(6, 0)
        )
        tk.Button(
            srv_frame,
            text="Add Location",
            command=self.add_location,
            bg="#7C3AED",
            fg="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            pady=5,
            cursor="hand2",
        ).grid(row=4, column=2, sticky="ew", padx=(4, 0), pady=(6, 0))

        for c in range(3):
            srv_frame.columnconfigure(c, weight=1)

        # Bottom card: Live Trackers Table
        table_frame = tk.LabelFrame(
            main,
            text=" 3. Live Chandigarh University Campus Trackers (SQLite) ",
            bg="#1E293B",
            fg="#F8FAFC",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=10,
        )
        table_frame.pack(fill="both", expand=True)

        toolbar = tk.Frame(table_frame, bg="#1E293B")
        toolbar.pack(fill="x", pady=(0, 6))
        tk.Button(
            toolbar,
            text="Refresh Tracker List",
            command=self.refresh_trackers,
            bg="#334155",
            fg="#FFFFFF",
            relief="flat",
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        cols = ("id", "name", "uid", "role", "nearest", "note", "updated")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")
        headings = {
            "id": ("ID", 45),
            "name": ("Name", 140),
            "uid": ("UID", 95),
            "role": ("Role", 75),
            "nearest": ("Nearest CU Block", 220),
            "note": ("Status Note", 170),
            "updated": ("Updated At", 130),
        }
        for col, (label, width) in headings.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(fill="both", expand=True)

    def _labeled_entry(self, parent, label, var, row):
        tk.Label(parent, text=label, bg="#1E293B", fg="#CBD5E1", font=("Segoe UI", 9)).grid(
            row=row, column=0, sticky="w", pady=3, padx=(0, 8)
        )
        tk.Entry(parent, textvariable=var, width=30, bg="#0F172A", fg="#F8FAFC", insertbackground="#fff").grid(
            row=row, column=1, sticky="ew", pady=3
        )
        parent.columnconfigure(1, weight=1)

    def handle_generate(self):
        created = generate_website(
            site_title=self.title_var.get().strip() or "CU Campus Location Tracker",
            subtitle=self.subtitle_var.get().strip() or "Chandigarh University, Gharuan",
            accent_color=self.accent_var.get().strip() or "#C62828",
        )
        files_text = "\n".join(os.path.basename(p) for p in created)
        messagebox.showinfo("Website Generated", f"Generated website files in /website:\n{files_text}")

    def start_server(self):
        if self.httpd is not None:
            messagebox.showinfo("Server Running", "The server is already running.")
            return
        try:
            port = int(self.port_var.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Port", "Please enter a valid numeric port (e.g. 8000).")
            return

        # Ensure website files exist before starting
        if not os.path.exists(os.path.join(os.path.dirname(__file__), "website", "index.html")):
            generate_website(
                site_title=self.title_var.get().strip() or "CU Campus Location Tracker",
                subtitle=self.subtitle_var.get().strip() or "Chandigarh University, Gharuan",
                accent_color=self.accent_var.get().strip() or "#C62828",
            )

        try:
            self.httpd = create_server("127.0.0.1", port)
        except OSError as exc:
            messagebox.showerror("Server Error", f"Could not start server on port {port}:\n{exc}")
            return

        self.server_thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.server_thread.start()
        self.status_label.config(text=f"Server Status: Running at http://127.0.0.1:{port}", fg="#4ADE80")

    def stop_server(self):
        if self.httpd is None:
            return
        self.httpd.shutdown()
        self.httpd.server_close()
        self.httpd = None
        self.status_label.config(text="Server Status: Stopped", fg="#FBBF24")

    def open_website(self):
        if self.httpd is None:
            self.start_server()
        if self.httpd is not None:
            port = self.httpd.server_address[1]
            webbrowser.open(f"http://127.0.0.1:{port}")

    def add_location(self):
        code = self.loc_code_var.get().strip().upper()
        name = self.loc_name_var.get().strip()
        try:
            lat = float(self.loc_lat_var.get().strip())
            lon = float(self.loc_lon_var.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Coordinates", "Latitude and Longitude must be numbers.")
            return
        if not code or not name:
            messagebox.showerror("Missing Data", "Code and Name are required.")
            return

        with get_db() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO locations (code, name, category, lat, lon, description) VALUES (?, ?, ?, ?, ?, ?)",
                (code, name, "Academic", lat, lon, "Added via CU Location Tracker GUI."),
            )
            conn.commit()
        messagebox.showinfo("Location Added", f"Saved {name} ({code}) to CU campus database.")

    def refresh_trackers(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        with get_db() as conn:
            rows = conn.execute("SELECT * FROM trackers ORDER BY id DESC").fetchall()
        for r in rows:
            self.tree.insert(
                "",
                "end",
                values=(r["id"], r["person_name"], r["uid"], r["role"], r["nearest_place"], r["status_note"], r["updated_at"]),
            )

    def on_close(self):
        self.stop_server()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CULocationTrackerGUI(root)
    root.mainloop()
