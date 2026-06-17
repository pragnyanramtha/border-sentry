import threading
import json
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime

HOST = "0.0.0.0"
PORT = 8080

events = []
dashboard_html = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Border Sentry Dashboard</title>
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { font-family: 'Courier New', monospace; background: #0a0a0a; color: #00ff41; padding: 20px; }
  h1 { font-size: 1.5rem; margin-bottom: 20px; color: #00ff41; border-bottom: 1px solid #00ff41; padding-bottom: 10px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
  .card { background: #111; border: 1px solid #00ff41; padding: 15px; border-radius: 4px; }
  .card h3 { font-size: 0.8rem; color: #666; text-transform: uppercase; margin-bottom: 8px; }
  .card .value { font-size: 2rem; font-weight: bold; }
  .card .value.severe { color: #ff0040; }
  .card .value.critical { color: #ff6600; }
  .card .value.warning { color: #ffcc00; }
  .card .value.monitor { color: #00ccff; }
  table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
  th { text-align: left; padding: 8px; border-bottom: 1px solid #00ff41; color: #666; }
  td { padding: 8px; border-bottom: 1px solid #1a1a1a; }
  .sev { color: #ff0040; font-weight: bold; }
  .cri { color: #ff6600; }
  .war { color: #ffcc00; }
  .mon { color: #00ccff; }
  .info { color: #666; }
  #map { width: 100%; height: 200px; background: #0a0a0a; border: 1px solid #1a1a1a; border-radius: 4px; position: relative; overflow: hidden; }
  .blip { position: absolute; width: 8px; height: 8px; border-radius: 50%; }
  .blip.severe { background: #ff0040; box-shadow: 0 0 10px #ff0040; }
  .blip.critical { background: #ff6600; box-shadow: 0 0 8px #ff6600; }
  .blip.warning { background: #ffcc00; }
  .blip.monitor { background: #00ccff; }
  .status-dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 6px; }
  .status-dot.online { background: #00ff41; box-shadow: 0 0 6px #00ff41; }
  .status-dot.offline { background: #ff0040; }
</style>
</head>
<body>
<h1><span class="status-dot online" id="statusDot"></span>BORDER SENTRY - THREAT ANALYSIS</h1>
<div class="grid">
  <div class="card">
    <h3>Current Threat Level</h3>
    <div class="value info" id="threatLevel">MONITORING</div>
  </div>
  <div class="card">
    <h3>Last Detection</h3>
    <div class="value" id="lastDetection">---</div>
  </div>
  <div class="card">
    <h3>Total Events</h3>
    <div class="value" id="totalEvents">0</div>
  </div>
  <div class="card">
    <h3>System Uptime</h3>
    <div class="value" id="uptime">0s</div>
  </div>
</div>
<div class="card" style="margin-bottom:20px">
  <h3>Threat Map</h3>
  <div id="map">
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);color:#333;font-size:0.8rem">● SENSOR ARRAY</div>
    <div style="position:absolute;top:10%;left:50%;transform:translateX(-50%);color:#333;font-size:0.7rem">N</div>
    <div style="position:absolute;bottom:10%;left:50%;transform:translateX(-50%);color:#333;font-size:0.7rem">S</div>
    <div style="position:absolute;top:50%;left:5%;color:#333;font-size:0.7rem">W</div>
    <div style="position:absolute;top:50%;right:5%;color:#333;font-size:0.7rem">E</div>
  </div>
</div>
<div class="card">
  <h3>Detection Log</h3>
  <table>
    <thead><tr><th>Time</th><th>Direction</th><th>Distance</th><th>Threat</th><th>Confidence</th><th>Level</th></tr></thead>
    <tbody id="logBody"></tbody>
  </table>
</div>
<script>
const startTime = Date.now();
function updateStatusDot(online) {
  document.getElementById('statusDot').className = 'status-dot ' + (online ? 'online' : 'offline');
}
async function poll() {
  try {
    const r = await fetch('/api/events');
    const data = await r.json();
    updateStatusDot(true);
    const events = data.events;
    const last = events[events.length - 1];
    document.getElementById('totalEvents').textContent = events.length;
    document.getElementById('uptime').textContent = Math.floor((Date.now() - startTime) / 1000) + 's';
    if (last) {
      let levelClass = 'info';
      if (last.alert_level === 'SEVERE') levelClass = 'severe';
      else if (last.alert_level === 'CRITICAL') levelClass = 'critical';
      else if (last.alert_level === 'WARNING') levelClass = 'warning';
      else if (last.alert_level === 'MONITOR') levelClass = 'monitor';
      document.getElementById('threatLevel').className = 'value ' + levelClass;
      document.getElementById('threatLevel').textContent = last.alert_level;
      document.getElementById('lastDetection').textContent = last.direction + ' ' + last.distance_cm + 'cm';
    }
    const tbody = document.getElementById('logBody');
    tbody.innerHTML = events.slice(-50).reverse().map(e => {
      let cls = 'info';
      if (e.alert_level === 'SEVERE') cls = 'sev';
      else if (e.alert_level === 'CRITICAL') cls = 'cri';
      else if (e.alert_level === 'WARNING') cls = 'war';
      else if (e.alert_level === 'MONITOR') cls = 'mon';
      return '<tr><td>' + (e.timestamp ? e.timestamp.slice(11,19) : '') + '</td><td>' + e.direction + '</td><td>' + e.distance_cm + 'cm</td><td>' + e.threat_type + '</td><td>' + Math.round(e.confidence * 100) + '%</td><td class="' + cls + '">' + e.alert_level + '</td></tr>';
    }).join('');
    const map = document.getElementById('map');
    map.querySelectorAll('.blip').forEach(b => b.remove());
    if (last) {
      const dirMap = {NONE:0,LEFT:1,CENTER:2,RIGHT:3,MULTI:4};
      const angle = (dirMap[last.direction] || 0) * 90;
      const rad = angle * Math.PI / 180;
      const cx = map.offsetWidth / 2, cy = map.offsetHeight / 2;
      const r = Math.min(cx, cy) * 0.35;
      let blip = document.createElement('div');
      blip.className = 'blip ' + (last.alert_level ? last.alert_level.toLowerCase() : 'info');
      let x = cx + r * Math.sin(rad) - 4;
      let y = cy - r * Math.cos(rad) - 4;
      blip.style.left = x + 'px'; blip.style.top = y + 'px';
      map.appendChild(blip);
    }
  } catch(e) { updateStatusDot(false); }
  setTimeout(poll, 1000);
}
poll();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(dashboard_html.encode())
        elif self.path == "/api/events":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"events": events[-200:]}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


class DashboardServer:
    def push_event(self, event):
        events.append(event)

    def run(self):
        server = HTTPServer((HOST, PORT), Handler)
        print(f"[DASHBOARD] http://{HOST}:{PORT}")
        server.serve_forever()
