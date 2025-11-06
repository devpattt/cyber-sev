#!/usr/bin/env python3
"""
Flask server that serves a page which asks the visitor to share GPS location.
Received coordinates are saved to CSV and reverse-geocoded via Nominatim (OpenStreetMap).
Run: python server_with_location.py
Visit locally: http://127.0.0.1:5000/
Expose to phone with ngrok (recommended) so the page is HTTPS.
"""

from flask import Flask, request, render_template_string, jsonify
import csv
import os
import requests
from datetime import datetime

app = Flask(__name__)

# File to save locations
CSV_FILE = "received_locations.csv"

# Simple HTML + JS page that requests geolocation and posts it
HTML_PAGE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Share Your Location</title>
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <style>
    body { font-family: system-ui, sans-serif; padding: 1rem; max-width: 600px; margin: auto; }
    button { padding: 0.6rem 1rem; font-size: 1rem; border-radius: 8px; }
    pre { background:#f5f5f5; padding:10px; border-radius:6px; }
  </style>
</head>
<body>
  <h2>Share your location</h2>
  <p>Tap the button and allow the browser to share your location. Your consent will be recorded.</p>
  <button id="shareBtn">Share location</button>
  <p id="status"></p>
  <pre id="out"></pre>

<script>
document.getElementById('shareBtn').addEventListener('click', async () => {
  const out = document.getElementById('out');
  const status = document.getElementById('status');
  if (!navigator.geolocation) {
    status.textContent = "Geolocation is not supported by this browser.";
    return;
  }
  status.textContent = "Requesting location - please allow when prompted...";
  navigator.geolocation.getCurrentPosition(async (pos) => {
    const payload = {
      lat: pos.coords.latitude,
      lon: pos.coords.longitude,
      accuracy: pos.coords.accuracy,
      timestamp: pos.timestamp,
      user_agent: navigator.userAgent
    };
    out.textContent = JSON.stringify(payload, null, 2);
    status.textContent = "Sending to server...";
    try {
      const resp = await fetch('/submit_location', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
      });
      const j = await resp.json();
      status.textContent = j.status === 'ok' ? "Location sent successfully." : "Server error.";
      out.textContent += "\\n\\nServer response:\\n" + JSON.stringify(j, null, 2);
    } catch (err) {
      status.textContent = "Failed to send to server: " + err.message;
    }
  }, (err) => {
    status.textContent = "Error obtaining location: " + err.message;
  }, { enableHighAccuracy: true, timeout: 20000 });
});
</script>
</body>
</html>
"""

def ensure_csv_exists():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp_utc","lat","lon","accuracy_m","remote_ip","user_agent","address"])

def reverse_geocode(lat, lon):
    """
    Use Nominatim (OpenStreetMap) reverse geocoding.
    Respect usage policy: include a custom user-agent string.
    Note: Avoid heavy automated requests; this is for light/demo usage.
    """
    try:
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            "format": "jsonv2",
            "lat": lat,
            "lon": lon,
            "addressdetails": 1
        }
        headers = {
            "User-Agent": "ClinicLocationDemo/1.0 (your-email@example.com)"  # replace contact email ideally
        }
        r = requests.get(url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        j = r.json()
        return j.get("display_name", "")
    except Exception as e:
        # Reverse geocoding failure should not break saving raw coords
        return ""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/submit_location", methods=["POST"])
def submit_location():
    data = request.get_json(silent=True) or {}
    lat = data.get("lat")
    lon = data.get("lon")
    accuracy = data.get("accuracy")
    timestamp = datetime.utcnow().isoformat() + "Z"
    remote_ip = request.remote_addr
    user_agent = data.get("user_agent") or request.headers.get("User-Agent", "")

    # Basic validation
    if lat is None or lon is None:
        return jsonify({"status":"error", "reason":"missing coordinates"}), 400

    # Reverse geocode (best-effort)
    address = reverse_geocode(lat, lon)

    # Save to CSV
    ensure_csv_exists()
    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([timestamp, lat, lon, accuracy, remote_ip, user_agent, address])

    # Construct a map link for convenience (Google Maps)
    maps_link = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"

    return jsonify({
        "status": "ok",
        "saved": {
            "timestamp": timestamp, "lat": lat, "lon": lon, "accuracy": accuracy, "address": address
        },
        "maps_link": maps_link
    })

if __name__ == "__main__":
    # Run in debug for local testing. For production, use a proper WSGI server.
    app.run(host="0.0.0.0", port=5000, debug=True)
