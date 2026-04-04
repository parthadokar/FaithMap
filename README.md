# FaithMap

Interactive world map visualizing global religious demographics across 133+ countries. Built with React, D3.js, Chart.js, and TailwindCSS.

---

## Features

- **D3 choropleth world map** — countries colored by dominant religion with opacity encoding confidence
- **Contested countries** — dashed borders where no religion exceeds 55%
- **Mixed-population overlay** — diagonal hatch pattern for the secondary religion on large mixed-population countries
- **Region filter** — filter map and charts by Africa, Americas, Asia-Pacific, Europe, or MENA
- **Religion highlight** — click any bar in the chart to dim all non-matching countries on the map
- **Country card** — click any country to see the full religion breakdown with population figures
- **Zoom & pan** — scroll to zoom (up to 10×), drag to pan, double-click to reset

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 |
| Map | D3.js 7, TopoJSON |
| Charts | Chart.js 4 |
| Styling | TailwindCSS 3 |
| Build | Vite 5 |
| Serving | Nginx (Docker) or any static host |
| Data | Python 3, pandas — Pew Research Global Religious Futures |

---

## Quick Start

### Option 1: Docker (Recommended)

No Node.js or npm needed.

```bash
git clone https://github.com/your-username/faithmap.git
cd faithmap
cp .env.example .env   # optional: edit HOST_PORT if 3000 is taken
docker compose up --build
```

Open [http://localhost:3000](http://localhost:3000)

```bash
# Stop
docker compose down

# Rebuild after code changes
docker compose up --build
```

### Option 2: Local Development

**1. Install dependencies**

```bash
npm install
```

**2. (Optional) Regenerate data from CSV**

Place a Pew Research CSV in `data/raw/`, then run:

```bash
pip install pandas numpy
python3 pipeline/clean.py
```

If no CSV is present, the pipeline falls back to embedded 2020 Pew Research estimates automatically.

**3. Start development server**

```bash
npm run dev
# Open http://localhost:5173
```

**4. Production build**

```bash
npm run build
npm run preview   # preview at http://localhost:4173
```

---

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed.

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST_PORT` | `3000` | Host port for Docker Compose |

These variables are only used by Docker Compose for local development. Render.com and other platforms manage their own port binding via `render.yaml`.

---

## Data Pipeline

`pipeline/clean.py` transforms the Pew Research Center CSV into three static JSON files:

| Output | Description |
|--------|-------------|
| `static/global_totals.json` | World religion totals sorted by population |
| `static/countries.json` | Religion breakdown per country (ISO 3166-1 alpha-3 keys) |
| `static/regions.json` | Aggregates by world region (Africa, Americas, Asia-Pacific, Europe, MENA) |

Files are written to both `data/processed/` and `static/`. Column names are matched flexibly (`Christian`, `Christians`, `christianity %` all map to `Christianity`). Absolute population figures are used if present, otherwise UN 2020 estimates are applied.

---

## Project Structure

```
FaithMap/
├── src/
│   ├── App.jsx                   Root layout — fetches data, renders panels
│   ├── main.jsx                  React entry point
│   ├── index.css                 Global styles (Tailwind + CSS vars)
│   ├── components/
│   │   ├── WorldMap.jsx          D3 choropleth map (zoomable)
│   │   ├── GlobalBars.jsx        Chart.js horizontal bar chart
│   │   ├── CountryCard.jsx       Country detail panel
│   │   ├── RegionFilter.jsx      Region pill buttons
│   │   └── Header.jsx            Sticky top bar
│   ├── context/
│   │   └── MapContext.jsx        React context — shared app state
│   └── constants/
│       └── religions.js          Color palette + formatPop helper
├── static/
│   ├── world-110m.json           TopoJSON world map
│   ├── countries.json            Per-country religion data
│   ├── global_totals.json        World-level religion totals
│   └── regions.json              Regional aggregates
├── pipeline/
│   └── clean.py                  Python data processing script
├── data/
│   ├── raw/                      (gitignored) Raw Pew Research CSV
│   └── processed/                (gitignored) Generated JSON files
├── .env.example                  Environment variable template
├── Dockerfile
├── docker-compose.yml
└── nginx.conf
```

---

## Map Interactions

| Action | Result |
|--------|--------|
| Hover country | Tooltip: name, dominant religion, % |
| Click country | Opens country detail card |
| Scroll / pinch | Zoom in (up to 10×) |
| Drag | Pan map |
| Double-click | Reset zoom |
| Click bar chart | Highlight countries by that dominant religion |
| Click region pill | Filter map and chart to that region |

---

## Deployment

The `dist/` folder is a standard static site deployable anywhere.

**Docker / Render.com**
Configured via `render.yaml` — push to your repo and Render will build and deploy automatically.

**Netlify / Vercel**
- Build command: `npm run build`
- Publish directory: `dist`

**GitHub Pages**
```bash
npm run build
# Push dist/ to a gh-pages branch, or configure Pages to use /dist
```

---

## Troubleshooting

**`npm: command not found`** (VSCodium Flatpak)
Prefix npm commands with `host-spawn`:
```bash
host-spawn npm run dev
```

**Map shows but countries are grey**
JSON files are missing from `static/`. Re-run the pipeline:
```bash
python3 pipeline/clean.py
```

**`world-110m.json` missing**
```bash
curl -sL "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json" -o static/world-110m.json
```

**Port already in use**
Edit `.env` and change `HOST_PORT` to a free port, then restart Docker Compose.
Vite dev server auto-increments (e.g. 5174) — check terminal output for the actual URL.

---

## Data Attribution

Religious demographics from the [Pew Research Center — Global Religious Futures](https://www.pewresearch.org/religion/2015/04/02/religious-projections-2010-2050/) project. Pew Research Center bears no responsibility for the analyses or interpretations presented here.

Geographic data from [Natural Earth](https://www.naturalearthdata.com/) via `world-atlas`.
