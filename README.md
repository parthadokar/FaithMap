# FaithMap

A full-stack data visualization web application mapping world religion populations by country. Built with SvelteKit, D3.js, Chart.js, and TailwindCSS.

---

## Data Pipeline

The Python pipeline reads a Pew Research CSV from `data/raw/` and outputs three static JSON files. If no CSV is found, it falls back to embedded Pew 2020 Global Religious Futures estimates covering 133 countries.

### Requirements

```bash
pip install pandas numpy
```

### Running the pipeline

```bash
# Place your Pew Research CSV in data/raw/ (optional)
python3 pipeline/clean.py
```

Output files are written to both `data/processed/` and `static/` (so SvelteKit can serve them):

- `global_totals.json` — world religion totals sorted by population
- `countries.json` — per-country religion breakdown keyed by ISO 3166-1 alpha-3
- `regions.json` — regional aggregates (Africa, Americas, Asia-Pacific, Europe, MENA)

The pipeline expects a CSV with country names and religion percentage columns. Column names are matched flexibly (e.g. `Christian`, `Christians`, `christianity %` all map to `Christianity`). Absolute population figures are used if present, otherwise UN 2020 figures are applied.

---

## Svelte App

### Requirements

- Node.js 18+
- npm 9+

### Install dependencies

```bash
npm install
```

### Development server

```bash
npm run dev
```

Open [http://localhost:5173](http://localhost:5173)

### Production build

```bash
npm run build
npm run preview   # preview the built site at http://localhost:4173
```

The app is built as a fully static site via `@sveltejs/adapter-static`.

---

## Features

- **D3 choropleth world map** — countries colored by dominant religion with opacity encoding confidence. Large countries with mixed populations show a diagonal hatch overlay for the secondary religion.
- **Contested countries** — dashed borders where no religion exceeds 55%.
- **Region filter** — filter map and charts by Africa, Americas, Asia-Pacific, Europe, or MENA.
- **Religion highlight** — click any bar in the chart to dim all non-matching countries on the map.
- **Country card** — click any country to see full religion breakdown with population figures.

---

## Data Source

Pew Research Center's Global Religious Futures project.
[https://www.pewresearch.org/religion/2015/04/02/religious-projections-2010-2050/](https://www.pewresearch.org/religion/2015/04/02/religious-projections-2010-2050/)

Pew Research Center bears no responsibility for the analyses or interpretations of the data presented here.
# FaithMap
# FaithMap
