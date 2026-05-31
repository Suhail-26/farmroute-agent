# FarmRoute — AI-Powered Crop Delivery Optimizer

FarmRoute solves a real agricultural logistics problem: **which crops get delivered first, to which villages, in what order** — accounting for perishability, weather, road conditions, and distance.

Built for the Hermes AI Agent Hackathon.

## How It Works

### Multi-Step Agent Reasoning (7 phases)

1. **Load Crop Profiles** — Each crop has spoilage rate, ideal/max temp
2. **Check Weather** — Real seasonal simulation per village (temp, humidity, wind, conditions)
3. **Compute Spoilage** — `base_hours × weather_multiplier = effective_spoilage_hours`
4. **Rank Deliveries** — Priority = `urgency × weather_risk × distance_factor`
5. **Road Disruption Check** — 25% chance per village (flooding, construction, fallen trees...)
6. **Build Optimal Route** — Greedy selection by priority score
7. **Score & Learn** — Delivery score + memory system learns from past runs

### Animated Terminal UI

- **SSE streaming** — watch the AI think step-by-step in a terminal feed
- **Animated map** — agent dot travels SVG paths between farm and villages
- **Live cards** — crop spoilage %, weather, and route cards update in real-time
- **Score bar** — animated gradient fill from red→yellow→green
- **Disruption toasts** — road alerts pop up when issues are detected

### Memory / Learning System

- Every run is saved to `memory.json`
- Critical spoilage events generate lessons
- Road disruptions are remembered for future route planning
- Past sessions influence future delivery priority

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# → http://localhost:5000
```

Click **RUN SIMULATION** and watch the AI plan deliveries.

## Tech Stack

- **Backend**: Flask (Python) with SSE streaming, seeded random weather simulation
- **Frontend**: Vanilla HTML/CSS/JS — zero dependencies, terminal aesthetic
- **Data model**: 3 crops × 6 villages × dynamic weather × road disruptions

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Terminal UI |
| POST | `/api/stream` | SSE streaming simulation (animated) |
| POST | `/api/run` | Non-SSE simulation (returns full JSON) |
| POST | `/api/plan` | Plan-only endpoint |
| GET | `/api/memory` | View memory/lessons |
| GET | `/api/crops` | Crop definitions |
| GET | `/api/villages` | Village list |

## Project Structure

```
farmroute-agent/
├── app.py              # Flask server + simulation engine
├── templates/
│   └── index.html      # Animated terminal UI
├── memory.json         # Persistent learning data (auto-generated)
├── requirements.txt
└── README.md
```
