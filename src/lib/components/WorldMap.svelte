<script>
  import { onMount, onDestroy } from 'svelte';
  import * as d3 from 'd3';
  import * as topojson from 'topojson-client';
  import { RELIGIONS } from '$lib/constants/religions.js';
  import {
    selectedCountry,
    hoveredCountry,
    countriesData,
    selectedRegion,
    highlightedReligion
  } from '$lib/stores/mapStore.js';

  let svgEl;
  let tooltipEl;
  let tooltipVisible = false;
  let tooltipX = 0;
  let tooltipY = 0;
  let tooltipContent = { name: '', religion: '', pct: 0, color: '' };

  let width = 0;
  let height = 0;
  let resizeObserver;

  // Numeric ISO → alpha-3 from TopoJSON world-atlas
  // (countries-110m uses numeric UN codes)
  const NUM_TO_ISO3 = {
    4:'AFG',8:'ALB',12:'DZA',20:'AND',24:'AGO',28:'ATG',32:'ARG',36:'AUS',
    40:'AUT',31:'AZE',44:'BHS',48:'BHR',50:'BGD',52:'BRB',112:'BLR',56:'BEL',
    84:'BLZ',204:'BEN',64:'BTN',68:'BOL',70:'BIH',72:'BWA',76:'BRA',96:'BRN',
    100:'BGR',854:'BFA',108:'BDI',132:'CPV',116:'KHM',120:'CMR',124:'CAN',
    140:'CAF',148:'TCD',152:'CHL',156:'CHN',170:'COL',174:'COM',178:'COG',
    180:'COD',188:'CRI',191:'HRV',192:'CUB',196:'CYP',203:'CZE',208:'DNK',
    262:'DJI',212:'DMA',214:'DOM',218:'ECU',818:'EGY',222:'SLV',226:'GNQ',
    232:'ERI',233:'EST',748:'SWZ',231:'ETH',242:'FJI',246:'FIN',250:'FRA',
    266:'GAB',270:'GMB',268:'GEO',276:'DEU',288:'GHA',300:'GRC',308:'GRD',
    320:'GTM',324:'GIN',624:'GNB',328:'GUY',332:'HTI',340:'HND',348:'HUN',
    352:'ISL',356:'IND',360:'IDN',364:'IRN',368:'IRQ',372:'IRL',376:'ISR',
    380:'ITA',384:'CIV',388:'JAM',392:'JPN',400:'JOR',398:'KAZ',404:'KEN',
    296:'KIR',408:'PRK',410:'KOR',414:'KWT',417:'KGZ',418:'LAO',428:'LVA',
    422:'LBN',426:'LSO',430:'LBR',434:'LBY',438:'LIE',440:'LTU',442:'LUX',
    450:'MDG',454:'MWI',458:'MYS',462:'MDV',466:'MLI',470:'MLT',584:'MHL',
    478:'MRT',480:'MUS',484:'MEX',583:'FSM',498:'MDA',492:'MCO',496:'MNG',
    499:'MNE',504:'MAR',508:'MOZ',104:'MMR',516:'NAM',520:'NRU',524:'NPL',
    528:'NLD',554:'NZL',558:'NIC',562:'NER',566:'NGA',807:'MKD',578:'NOR',
    512:'OMN',586:'PAK',585:'PLW',275:'PSE',591:'PAN',598:'PNG',600:'PRY',
    604:'PER',608:'PHL',616:'POL',620:'PRT',634:'QAT',642:'ROU',643:'RUS',
    646:'RWA',659:'KNA',662:'LCA',670:'VCT',882:'WSM',674:'SMR',678:'STP',
    682:'SAU',686:'SEN',688:'SRB',690:'SYC',694:'SLE',702:'SGP',703:'SVK',
    705:'SVN',90:'SLB',706:'SOM',710:'ZAF',410:'KOR',728:'SSD',724:'ESP',
    144:'LKA',736:'SDN',740:'SUR',752:'SWE',756:'CHE',760:'SYR',158:'TWN',
    762:'TJK',834:'TZA',764:'THA',626:'TLS',768:'TGO',776:'TON',780:'TTO',
    788:'TUN',792:'TUR',795:'TKM',798:'TUV',800:'UGA',804:'UKR',784:'ARE',
    826:'GBR',840:'USA',858:'URY',860:'UZB',548:'VUT',862:'VEN',704:'VNM',
    887:'YEM',894:'ZMB',716:'ZWE',388:'JAM',292:'GIB',831:'GGY',
    // Kosovo (not in standard TopoJSON but included in some builds)
    383:'XKX'
  };

  let worldData = null;
  let countries = {};
  let region = 'World';
  let highlighted = null;
  let currentZoom = 1;
  let zoomBehavior = null;

  const unsubRegion = selectedRegion.subscribe(v => { region = v; renderFill(); });
  const unsubHighlight = highlightedReligion.subscribe(v => { highlighted = v; renderFill(); });
  const unsubCountries = countriesData.subscribe(v => { countries = v; renderFill(); });

  function getCountryData(iso3) {
    return countries[iso3] || null;
  }

  function getFill(iso3) {
    const d = getCountryData(iso3);
    if (!d) return RELIGIONS.Neutral.color;
    const rel = RELIGIONS[d.dominant] || RELIGIONS.Neutral;
    return rel.color;
  }

  function getFillOpacity(iso3) {
    const d = getCountryData(iso3);
    if (!d) return 1;
    return 0.4 + (d.dominantPct / 100) * 0.6;
  }

  function getStroke(iso3) {
    const d = getCountryData(iso3);
    if (!d) return '#2A2A2A';
    if (d.dominant === 'Christianity') return RELIGIONS.Christianity.borderColor;
    if (d.contested) return (RELIGIONS[d.dominant] || RELIGIONS.Neutral).borderColor;
    return '#2A2A2A';
  }

  function getStrokeDash(iso3) {
    const d = getCountryData(iso3);
    if (!d) return 'none';
    return d.contested ? '4,2' : 'none';
  }

  function getStrokeWidth(iso3) {
    const d = getCountryData(iso3);
    if (!d) return 0.5;
    if (d.dominant === 'Christianity') return 1;
    if (d.contested) return 1;
    return 0.5;
  }

  function isRegionDimmed(iso3) {
    if (region === 'World') return false;
    const d = getCountryData(iso3);
    if (!d) return true;
    return d.region !== region;
  }

  function isHighlightDimmed(iso3) {
    if (!highlighted) return false;
    const d = getCountryData(iso3);
    if (!d) return true;
    return d.dominant !== highlighted;
  }

  function getOpacity(iso3) {
    if (isRegionDimmed(iso3) || isHighlightDimmed(iso3)) return 0.1;
    return 1;
  }

  function renderFill() {
    if (!svgEl || !worldData) return;
    const svg = d3.select(svgEl);

    svg.selectAll('path.country-base')
      .attr('fill', d => getFill(NUM_TO_ISO3[d.id]))
      .attr('fill-opacity', d => getFillOpacity(NUM_TO_ISO3[d.id]))
      .attr('stroke', d => getStroke(NUM_TO_ISO3[d.id]))
      .attr('stroke-dasharray', d => getStrokeDash(NUM_TO_ISO3[d.id]))
      .attr('stroke-width', d => getStrokeWidth(NUM_TO_ISO3[d.id]) / currentZoom)
      .attr('opacity', d => getOpacity(NUM_TO_ISO3[d.id]));

    svg.selectAll('path.country-hatch')
      .attr('opacity', d => {
        const iso3 = NUM_TO_ISO3[d.id];
        const baseOp = getOpacity(iso3);
        const cd = getCountryData(iso3);
        if (!cd) return 0;
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        if (!secondary) return 0;
        return baseOp * (secondary.pct / 100) * 0.7;
      });
  }

  function resetZoom() {
    if (!svgEl || !zoomBehavior) return;
    d3.select(svgEl)
      .transition().duration(400)
      .call(zoomBehavior.transform, d3.zoomIdentity);
  }

  function buildHatchPatterns(defs) {
    Object.entries(RELIGIONS).forEach(([name, rel]) => {
      if (name === 'Neutral') return;
      const pattern = defs.append('pattern')
        .attr('id', `hatch-${name}`)
        .attr('patternUnits', 'userSpaceOnUse')
        .attr('width', 4)
        .attr('height', 4)
        .attr('patternTransform', 'rotate(45)');
      pattern.append('line')
        .attr('x1', 0).attr('y1', 0)
        .attr('x2', 0).attr('y2', 4)
        .attr('stroke', rel.hatchColor)
        .attr('stroke-width', 1);
    });
  }

  function draw() {
    if (!svgEl || !worldData || width === 0) return;

    const svg = d3.select(svgEl);
    svg.selectAll('*').remove();
    currentZoom = 1;

    const projection = d3.geoNaturalEarth1()
      .scale(width / 6.2)
      .translate([width / 2, height / 2]);

    const path = d3.geoPath().projection(projection);

    // Ocean background (outside zoom group so it always fills)
    svg.append('rect')
      .attr('width', width)
      .attr('height', height)
      .attr('fill', '#1A2332');

    // Defs for hatch patterns
    const defs = svg.append('defs');
    buildHatchPatterns(defs);

    // All map content lives in this group — zoom transforms apply here
    const g = svg.append('g').attr('class', 'map-g');

    const countriesGeo = topojson.feature(worldData, worldData.objects.countries);

    // Graticule (behind countries)
    const graticule = d3.geoGraticule()();
    g.append('path')
      .datum(graticule)
      .attr('d', path)
      .attr('fill', 'none')
      .attr('stroke', '#1E2D40')
      .attr('stroke-width', 0.3)
      .attr('pointer-events', 'none');

    // Base country paths
    g.selectAll('path.country-base')
      .data(countriesGeo.features)
      .enter()
      .append('path')
      .attr('class', 'country-base')
      .attr('d', path)
      .attr('fill', d => getFill(NUM_TO_ISO3[d.id]))
      .attr('fill-opacity', d => getFillOpacity(NUM_TO_ISO3[d.id]))
      .attr('stroke', d => getStroke(NUM_TO_ISO3[d.id]))
      .attr('stroke-dasharray', d => getStrokeDash(NUM_TO_ISO3[d.id]))
      .attr('stroke-width', d => getStrokeWidth(NUM_TO_ISO3[d.id]))
      .attr('opacity', d => getOpacity(NUM_TO_ISO3[d.id]))
      .style('cursor', 'pointer')
      .on('mousemove', handleMouseMove)
      .on('mouseout', handleMouseOut)
      .on('click', handleClick);

    // Hatch overlay for large countries with dominant < 75%
    const largeFeatures = countriesGeo.features.filter(d => {
      const iso3 = NUM_TO_ISO3[d.id];
      const cd = getCountryData(iso3);
      return cd && cd.tier === 'large' && cd.dominantPct < 75;
    });

    g.selectAll('path.country-hatch')
      .data(largeFeatures)
      .enter()
      .append('path')
      .attr('class', 'country-hatch')
      .attr('d', path)
      .attr('fill', d => {
        const iso3 = NUM_TO_ISO3[d.id];
        const cd = getCountryData(iso3);
        if (!cd) return 'none';
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        if (!secondary) return 'none';
        return `url(#hatch-${secondary.religion})`;
      })
      .attr('opacity', d => {
        const iso3 = NUM_TO_ISO3[d.id];
        const baseOp = getOpacity(iso3);
        const cd = getCountryData(iso3);
        if (!cd) return 0;
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        if (!secondary) return 0;
        return baseOp * (secondary.pct / 100) * 0.7;
      })
      .attr('pointer-events', 'none');

    // Zoom behavior
    zoomBehavior = d3.zoom()
      .scaleExtent([1, 10])
      .translateExtent([[0, 0], [width, height]])
      .on('zoom', (event) => {
        const { transform } = event;
        currentZoom = transform.k;
        g.attr('transform', transform);
        // Scale stroke widths down so borders stay thin when zoomed
        g.selectAll('path.country-base')
          .attr('stroke-width', d => getStrokeWidth(NUM_TO_ISO3[d.id]) / currentZoom);
        g.selectAll('path.graticule')
          .attr('stroke-width', 0.3 / currentZoom);
      });

    svg.call(zoomBehavior);

    // Double-click resets zoom instead of zooming further
    svg.on('dblclick.zoom', null);
    svg.on('dblclick', () => resetZoom());
  }

  function handleMouseMove(event, d) {
    const iso3 = NUM_TO_ISO3[d.id];
    hoveredCountry.set(iso3 || null);

    const cd = getCountryData(iso3);
    if (cd) {
      const rel = RELIGIONS[cd.dominant] || RELIGIONS.Neutral;
      tooltipContent = {
        name: cd.name,
        religion: rel.label,
        pct: cd.dominantPct,
        color: rel.color,
        border: rel.borderColor
      };
      tooltipVisible = true;
    } else {
      tooltipVisible = false;
    }

    const rect = svgEl.getBoundingClientRect();
    tooltipX = event.clientX - rect.left + 14;
    tooltipY = event.clientY - rect.top - 10;
  }

  function handleMouseOut() {
    hoveredCountry.set(null);
    tooltipVisible = false;
  }

  function handleClick(event, d) {
    const iso3 = NUM_TO_ISO3[d.id];
    const cd = getCountryData(iso3);
    if (cd) selectedCountry.set(cd);
  }

  onMount(async () => {
    resizeObserver = new ResizeObserver(entries => {
      const entry = entries[0];
      width = entry.contentRect.width;
      height = entry.contentRect.height;
      draw();
    });
    resizeObserver.observe(svgEl.parentElement);

    try {
      const res = await fetch('/world-110m.json');
      worldData = await res.json();
      width = svgEl.parentElement.clientWidth;
      height = svgEl.parentElement.clientHeight;
      draw();
    } catch (e) {
      console.error('Failed to load world-110m.json', e);
    }
  });

  onDestroy(() => {
    unsubRegion();
    unsubHighlight();
    unsubCountries();
    if (resizeObserver) resizeObserver.disconnect();
  });
</script>

<div class="map-container">
  <svg bind:this={svgEl} {width} {height}></svg>

  {#if currentZoom > 1.05}
    <div class="zoom-controls">
      <button class="zoom-reset" on:click={resetZoom} title="Reset zoom">
        ⊡ Reset
      </button>
      <span class="zoom-level">{currentZoom.toFixed(1)}×</span>
    </div>
  {/if}

  {#if tooltipVisible}
    <div
      class="tooltip"
      style="left:{tooltipX}px; top:{tooltipY}px"
    >
      <div class="tooltip-name">{tooltipContent.name}</div>
      <div class="tooltip-religion">
        <span
          class="swatch"
          style="background:{tooltipContent.color}; outline: 1px solid {tooltipContent.border}"
        ></span>
        {tooltipContent.religion} · {tooltipContent.pct}%
      </div>
      <div class="tooltip-hint">Click for full breakdown</div>
    </div>
  {/if}
</div>

<style>
  .map-container {
    position: relative;
    width: 100%;
    height: 100%;
    overflow: hidden;
  }

  svg {
    display: block;
    width: 100%;
    height: 100%;
  }

  .tooltip {
    position: absolute;
    pointer-events: none;
    background: #1E1E1E;
    border: 1px solid #3A3A3A;
    border-radius: 6px;
    padding: 8px 10px;
    min-width: 160px;
    z-index: 100;
    box-shadow: 0 4px 12px rgba(0,0,0,0.5);
  }

  .tooltip-name {
    font-weight: 600;
    font-size: 13px;
    color: #F0EDE8;
    margin-bottom: 4px;
  }

  .tooltip-religion {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    color: #C8C5C0;
  }

  .swatch {
    display: inline-block;
    width: 10px;
    height: 10px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  .tooltip-hint {
    font-size: 10px;
    color: #6E6B66;
    margin-top: 4px;
  }

  .zoom-controls {
    position: absolute;
    bottom: 14px;
    left: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    z-index: 50;
  }

  .zoom-reset {
    background: #1E1E1E;
    border: 1px solid #3A3A3A;
    color: #C8C5C0;
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 4px;
    cursor: pointer;
  }
  .zoom-reset:hover {
    background: #2A2A2A;
    color: #F0EDE8;
  }

  .zoom-level {
    font-size: 11px;
    color: #6E6B66;
  }
</style>
