# ESP32 IoT Dashboard
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Issues](https://img.shields.io/github/issues/aezzahir/ESP32-LIVE-SENSOR)](https://github.com/aezzahir/ESP32-LIVE-SENSOR/issues)

📊 Real-time IoT condition-monitoring system built with **ESP32**, **FastAPI**, **PostgreSQL**, **React (Vite)**, and **Docker Compose**.
This project demonstrates an end-to-end pipeline: collect sensor data on an ESP32 board, ingest it through a REST API, store it, and visualize it live on a web dashboard.

---

## ✨ Features

* 🔌 **ESP32 Firmware**

  * Connects to Wi-Fi (SSID/PASS from `secret.h`).
  * Reads potentiometer (ADC) values.
  * Pushes JSON data to FastAPI backend via REST.

* ⚙️ **Backend (FastAPI + PostgreSQL)**

  * REST API to ingest sensor metrics (`/ingest`).
  * Store metrics in PostgreSQL.
  * WebSocket endpoint (`/ws`) for live streaming to frontend.
  * Health check at `/healthz`.

* 💻 **Frontend (React + Recharts + Vite)**

  * Real-time line chart of sensor values.
  * Auto-fetch last N metrics and subscribe to live updates.
  * Responsive UI with modern design.

* 📦 **Docker Compose**

  * 1-click spin-up of `api`, `frontend`, and `postgres`.
  * Configurable via `.env`.

---

## 🖼️ System Architecture

```
ESP32 → FastAPI → PostgreSQL
          ↓
       WebSocket
          ↓
       React UI
```

---

## 📂 Project Structure

```
esp32-iot/
├── backend/           # FastAPI + SQLAlchemy
│   ├── api/           # main.py, models, routes
│   └── requirements.txt
├── frontend/          # React + Vite dashboard
│   ├── src/
│   │   ├── App.tsx
│   │   └── components/LiveChart.tsx
├── esp32/             # ESP32 firmware (PlatformIO)
│   ├── src/main.cpp
│   └── include/secret.h
├── docker-compose.yml
└── README.md
```

---

## ⚡ Getting Started

### 1. Clone & setup

```bash
git clone https://github.com/aezzahir/ESP32-LIVE-SENSOR.git
cd ESP32-LIVE-SENSOR
```

### 2. Configure environment

Create `.env` in project root:

```env
POSTGRES_USER=backend_user
POSTGRES_PASSWORD=pass123
POSTGRES_DB=esp32_db
BACKEND_HTTP=http://localhost:8000
BACKEND_WS=ws://localhost:8000/ws
```

### 3. Run services

```bash
docker compose up --build
```

* API → [http://localhost:8000](http://localhost:8000)
* Frontend → [http://localhost:5173](http://localhost:5173)

### 4. Flash ESP32 firmware

* Update `include/secret.h`:

  ```cpp
  const char* WIFI_SSID     = "YOUR_WIFI";
  const char* WIFI_PASSWORD = "YOUR_PASS";
  String BACKEND = "http://<YOUR_IP>:8000";
  const char* DEVICE_ID = "esp32-01";
  const char* API_KEY   = "devkey123";
  ```
* Upload via PlatformIO:

  ```bash
  pio run --target upload
  pio device monitor
  ```

---

## 🔍 Example API Usage

### Ingest metric

```bash
curl -X POST http://localhost:8000/ingest \
  -H "Content-Type: application/json" \
  -d '{"device_id":"esp32-01","metric":"pot","value":1234,"norm":0.30}'
```

### Latest metrics

```bash
curl "http://localhost:8000/metrics/latest?metric=pot&limit=3"
```

---

## 📊 Demo Dashboard

After flashing ESP32 and running `docker compose up`, open:

👉 [http://localhost:5173](http://localhost:5173)

You'll see a real-time line chart updating with sensor values.

![Live Dashboard](docs/dashboard.png)
[![Watch the demo](docs/dashboard.png)](docs/demo.mov)

---

## 🚀 Use Cases

* Machine condition monitoring: stream vibration, temperature, or other health indicators from equipment.
* Real-time sensor dashboards and IoT proof-of-concepts.
* Foundation for edge-to-cloud predictive maintenance pipelines.

---

## 🗺️ Roadmap

- [ ] Support vibration/temperature sensors alongside the ADC input
- [ ] Online anomaly detection on the incoming stream (rolling statistics)
- [ ] Alerting when a monitored metric drifts out of its healthy band

---

## 🛠️ Tech Stack

* **Hardware**: ESP32 (DOIT DevKit V1), potentiometer.
* **Backend**: FastAPI, SQLAlchemy, PostgreSQL.
* **Frontend**: React, Vite, Recharts.
* **DevOps**: Docker, Docker Compose.

---

## 📜 License

MIT — free to use & modify.
