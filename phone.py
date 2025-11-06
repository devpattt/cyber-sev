# server.py
from flask import Flask, request, render_template_string, jsonify

app = Flask(__name__)

# Simple page that asks for geolocation and posts it back to /submit_location
PAGE = """
<!doctype html>
<html>
  <head><meta charset="utf-8"><title>Share location</title></head>
  <body>
    <h2>Please share your location</h2>
    <p>Click the button and allow the browser to share your location.</p>
    <button id="btn">Share location</button>
    <pre id="out"></pre>
    <script>
      document.getElementById('btn').addEventListener('click', () => {
        if (!navigator.geolocation) {
          document.getElementById('out').textContent = "Geolocation not supported.";
          return;
        }
        navigator.geolocation.getCurrentPosition(async (pos) => {
          const data = { lat: pos.coords.latitude, lon: pos.coords.longitude, accuracy: pos.coords.accuracy };
          document.getElementById('out').textContent = JSON.stringify(data, null, 2);
          const resp = await fetch('/submit_location', {
            method: 'POST',
            headers: {'Content-Type':'application/json'},
            body: JSON.stringify(data)
          });
          const j = await resp.json();
          console.log(j);
        }, (err) => {
          document.getElementById('out').textContent = "Error: " + err.message;
        }, { enableHighAccuracy: true });
      });
    </script>
  </body>
</html>
"""

@app.route("/")
def index():
    # This is the link you would send in the SMS
    return render_template_string(PAGE)

@app.route("/submit_location", methods=["POST"])
def submit_location():
    data = request.get_json(silent=True) or {}
    # Here you would save to DB, notify user, etc.
    # Always record that user consented (e.g., timestamp+IP+user agent)
    print("Received location:", data)
    return jsonify({"status": "ok", "received": data})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
