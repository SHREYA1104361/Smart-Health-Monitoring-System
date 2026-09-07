# ❤️ Smart-Health-Monitoring-System —  Dashboard

Real-time dashboard for your ESP8266 heartbeat monitoring project.

## Project Files

| File | Description |
|---|---|
| `app.py` | Streamlit dashboard (run this) |
| `Test02.csv` | Your recorded heartbeat data |
| `Heartbeat_Cloud.ino` | ESP8266 Arduino firmware |
| `AppScript.txt` | Google Apps Script (Sheets logger) |
| `requirements.txt` | Python dependencies |

## Run the App

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Pages

- **📡 Live Monitor** — Real-time BPM, ECG waveform, history chart, zone split
  - Toggle between **simulated sensor** or **Test02.csv replay**
- **📊 CSV Analysis** — Full analysis of your Test02.csv data
- **⚙️ Arduino Code** — View Heartbeat_Cloud.ino with hardware details
- **📋 Google App Script** — View the Sheets logger script

## Connect Real Hardware

Replace the simulation in `app.py` with a ThingSpeak fetch:

```python
import requests
r = requests.get(
    f"https://api.thingspeak.com/channels/2318658/feeds/last.json"
    f"?api_key=YOUR_READ_API_KEY"
)
hr = int(r.json()["field1"])
```

## Hardware (from Heartbeat_Cloud.ino)

- **Board**: ESP8266 (NodeMCU)
- **Sensor**: Pulse sensor → Pin A0
- **LEDs**: D1 (High), D2 (Normal), D3 (Low)
- **Interval**: Every 2 seconds
- **Cloud**: ThingSpeak + Blynk + Google Sheets
