# FaithMap

Interactive world map visualizing global religious demographics across 133+ countries. Built with SvelteKit, D3.js, Chart.js, and TailwindCSS.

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
| Frontend | SvelteKit 2, Svelte 4 |
| Map | D3.js 7, TopoJSON |
| Charts | Chart.js 4 |
| Styling | TailwindCSS 3 |
| Build | Vite 5, `@sveltejs/adapter-static` |
| Serving | Nginx (Docker) or any static host |
| Data | Python 3, pandas — Pew Research Global Religious Futures |

---

## Quick Start

### Option 1: Docker (Recommended)

No Node.js or npm needed.

```bash
git clone https://github.com/your-username/faithmap.git
cd faithmap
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

**1. Download the TopoJSON world map**

```bash
curl -sL "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-110m.json" -o static/world-110m.json
```

**2. Install dependencies**

```bash
pip install pandas numpy
npm install
```

**3. (Optional) Regenerate data from CSV**

Place a Pew Research CSV in `data/raw/`, then run:

```bash
python3 pipeline/clean.py
```

If no CSV is present, the pipeline falls back to embedded 2020 Pew Research estimates automatically.

**4. Start development server**

```bash
npm run dev
# Open http://localhost:5173
```

**5. Production build**

```bash
npm run build
npm run preview   # preview at http://localhost:4173
```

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
│   ├── routes/
│   │   ├── +page.svelte          Main layout
│   │   └── +page.js              Data load function
│   ├── lib/
│   │   ├── components/
│   │   │   ├── WorldMap.svelte   D3 choropleth map (zoomable)
│   │   │   ├── GlobalBars.svelte Chart.js horizontal bar chart
│   │   │   ├── CountryCard.svelte Country detail panel
│   │   │   ├── RegionFilter.svelte Region pill buttons
│   │   │   └── Header.svelte     Sticky top bar
│   │   ├── stores/
│   │   │   └── mapStore.js       Svelte shared state
│   │   └── constants/
│   │       └── religions.js      Color palette + formatPop helper
│   └── app.css                   Global styles (Tailwind + CSS vars)
├── static/
│   ├── world-110m.json           TopoJSON world map
│   ├── countries.json            Per-country religion data
│   ├── global_totals.json        World-level religion totals
│   └── regions.json              Regional aggregates
├── pipeline/
│   └── clean.py                  Python data processing script
├── data/
│   ├── raw/                      (gitignored) Raw Pew Research CSV
│   └── processed/                Generated JSON files
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
└── SETUP.md                      Detailed setup guide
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

The `build/` folder is a standard static site deployable anywhere:

**GitHub Pages**
```bash
npm run build
# Push build/ to a gh-pages branch, or configure Pages to use /build
```

**Netlify / Vercel**
- Build command: `npm run build`
- Publish directory: `build`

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
Re-run the curl command from the setup steps above.

**Port already in use**
Vite auto-increments to the next available port (e.g. 5174). Check terminal output for the actual URL.

---

## Data Attribution

Religious demographics from the [Pew Research Center — Global Religious Futures](https://www.pewresearch.org/religion/2015/04/02/religious-projections-2010-2050/) project. Pew Research Center bears no responsibility for the analyses or interpretations presented here.

Geographic data from [Natural Earth](https://www.naturalearthdata.com/) via `world-atlas`.
