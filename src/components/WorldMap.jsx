import { useEffect, useRef, useState } from 'react';
import * as d3 from 'd3';
import * as topojson from 'topojson-client';
import { RELIGIONS } from '../constants/religions.js';
import { useMap } from '../context/MapContext.jsx';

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
  705:'SVN',90:'SLB',706:'SOM',710:'ZAF',728:'SSD',724:'ESP',
  144:'LKA',736:'SDN',740:'SUR',752:'SWE',756:'CHE',760:'SYR',158:'TWN',
  762:'TJK',834:'TZA',764:'THA',626:'TLS',768:'TGO',776:'TON',780:'TTO',
  788:'TUN',792:'TUR',795:'TKM',798:'TUV',800:'UGA',804:'UKR',784:'ARE',
  826:'GBR',840:'USA',858:'URY',860:'UZB',548:'VUT',862:'VEN',704:'VNM',
  887:'YEM',894:'ZMB',716:'ZWE',292:'GIB',831:'GGY',383:'XKX'
};

export default function WorldMap() {
  const {
    countriesData, selectedRegion, highlightedReligion,
    setHoveredCountry, setSelectedCountry
  } = useMap();

  const svgRef = useRef(null);
  const containerRef = useRef(null);
  const worldDataRef = useRef(null);
  const zoomBehaviorRef = useRef(null);
  const currentZoomRef = useRef(1);

  // Keep latest state accessible inside D3 callbacks without re-drawing
  const countriesDataRef = useRef({});
  const selectedRegionRef = useRef('World');
  const highlightedReligionRef = useRef(null);

  const [displayZoom, setDisplayZoom] = useState(1);
  const [tooltip, setTooltip] = useState({ visible: false, x: 0, y: 0, content: {} });

  useEffect(() => { countriesDataRef.current = countriesData; }, [countriesData]);
  useEffect(() => { selectedRegionRef.current = selectedRegion; }, [selectedRegion]);
  useEffect(() => { highlightedReligionRef.current = highlightedReligion; }, [highlightedReligion]);

  // ── helpers ──────────────────────────────────────────────
  function getCD(iso3) {
    return countriesDataRef.current[iso3] || null;
  }

  function getFill(iso3) {
    const d = getCD(iso3);
    if (!d) return RELIGIONS.Neutral.color;
    return (RELIGIONS[d.dominant] || RELIGIONS.Neutral).color;
  }

  function getFillOpacity(iso3) {
    const d = getCD(iso3);
    if (!d) return 1;
    return 0.4 + (d.dominantPct / 100) * 0.6;
  }

  function getStroke(iso3) {
    const d = getCD(iso3);
    if (!d) return '#2A2A2A';
    if (d.dominant === 'Christianity') return RELIGIONS.Christianity.borderColor;
    if (d.contested) return (RELIGIONS[d.dominant] || RELIGIONS.Neutral).borderColor;
    return '#2A2A2A';
  }

  function getStrokeDash(iso3) {
    const d = getCD(iso3);
    return d?.contested ? '4,2' : 'none';
  }

  function getStrokeWidth(iso3) {
    const d = getCD(iso3);
    if (!d) return 0.5;
    if (d.dominant === 'Christianity' || d.contested) return 1;
    return 0.5;
  }

  function getOpacity(iso3) {
    const region = selectedRegionRef.current;
    const highlighted = highlightedReligionRef.current;
    const d = getCD(iso3);
    const regionDimmed = region !== 'World' && (!d || d.region !== region);
    const hlDimmed = highlighted && (!d || d.dominant !== highlighted);
    return regionDimmed || hlDimmed ? 0.1 : 1;
  }

  function renderFill() {
    if (!svgRef.current || !worldDataRef.current) return;
    const svg = d3.select(svgRef.current);
    const zoom = currentZoomRef.current;

    svg.selectAll('path.country-base')
      .attr('fill', d => getFill(NUM_TO_ISO3[d.id]))
      .attr('fill-opacity', d => getFillOpacity(NUM_TO_ISO3[d.id]))
      .attr('stroke', d => getStroke(NUM_TO_ISO3[d.id]))
      .attr('stroke-dasharray', d => getStrokeDash(NUM_TO_ISO3[d.id]))
      .attr('stroke-width', d => getStrokeWidth(NUM_TO_ISO3[d.id]) / zoom)
      .attr('opacity', d => getOpacity(NUM_TO_ISO3[d.id]));

    svg.selectAll('path.country-hatch')
      .attr('opacity', d => {
        const iso3 = NUM_TO_ISO3[d.id];
        const baseOp = getOpacity(iso3);
        const cd = getCD(iso3);
        if (!cd) return 0;
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        if (!secondary) return 0;
        return baseOp * (secondary.pct / 100) * 0.7;
      });
  }

  function resetZoom() {
    if (!svgRef.current || !zoomBehaviorRef.current) return;
    d3.select(svgRef.current)
      .transition().duration(400)
      .call(zoomBehaviorRef.current.transform, d3.zoomIdentity);
  }

  function buildHatchPatterns(defs) {
    Object.entries(RELIGIONS).forEach(([name, rel]) => {
      if (name === 'Neutral') return;
      const pattern = defs.append('pattern')
        .attr('id', `hatch-${name}`)
        .attr('patternUnits', 'userSpaceOnUse')
        .attr('width', 4).attr('height', 4)
        .attr('patternTransform', 'rotate(45)');
      pattern.append('line')
        .attr('x1', 0).attr('y1', 0)
        .attr('x2', 0).attr('y2', 4)
        .attr('stroke', rel.hatchColor)
        .attr('stroke-width', 1);
    });
  }

  function draw(width, height) {
    if (!svgRef.current || !worldDataRef.current || width === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();
    currentZoomRef.current = 1;
    setDisplayZoom(1);

    const projection = d3.geoNaturalEarth1()
      .scale(width / 6.2)
      .translate([width / 2, height / 2]);
    const path = d3.geoPath().projection(projection);

    svg.append('rect').attr('width', width).attr('height', height).attr('fill', '#1A2332');

    const defs = svg.append('defs');
    buildHatchPatterns(defs);

    const g = svg.append('g').attr('class', 'map-g');
    const countriesGeo = topojson.feature(worldDataRef.current, worldDataRef.current.objects.countries);

    g.append('path')
      .datum(d3.geoGraticule()())
      .attr('d', path)
      .attr('fill', 'none')
      .attr('stroke', '#1E2D40')
      .attr('stroke-width', 0.3)
      .attr('pointer-events', 'none');

    g.selectAll('path.country-base')
      .data(countriesGeo.features)
      .enter().append('path')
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

    const largeFeatures = countriesGeo.features.filter(d => {
      const cd = getCD(NUM_TO_ISO3[d.id]);
      return cd && cd.tier === 'large' && cd.dominantPct < 75;
    });

    g.selectAll('path.country-hatch')
      .data(largeFeatures)
      .enter().append('path')
      .attr('class', 'country-hatch')
      .attr('d', path)
      .attr('fill', d => {
        const cd = getCD(NUM_TO_ISO3[d.id]);
        if (!cd) return 'none';
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        return secondary ? `url(#hatch-${secondary.religion})` : 'none';
      })
      .attr('opacity', d => {
        const iso3 = NUM_TO_ISO3[d.id];
        const baseOp = getOpacity(iso3);
        const cd = getCD(iso3);
        if (!cd) return 0;
        const secondary = cd.breakdown.find(b => b.religion !== cd.dominant);
        if (!secondary) return 0;
        return baseOp * (secondary.pct / 100) * 0.7;
      })
      .attr('pointer-events', 'none');

    zoomBehaviorRef.current = d3.zoom()
      .scaleExtent([1, 10])
      .translateExtent([[0, 0], [width, height]])
      .on('zoom', event => {
        const { transform } = event;
        currentZoomRef.current = transform.k;
        setDisplayZoom(transform.k);
        g.attr('transform', transform);
        g.selectAll('path.country-base')
          .attr('stroke-width', d => getStrokeWidth(NUM_TO_ISO3[d.id]) / transform.k);
      });

    svg.call(zoomBehaviorRef.current);
    svg.on('dblclick.zoom', null);
    svg.on('dblclick', () => resetZoom());
  }

  function handleMouseMove(event, d) {
    const iso3 = NUM_TO_ISO3[d.id];
    setHoveredCountry(iso3 || null);
    const cd = getCD(iso3);
    if (cd) {
      const rel = RELIGIONS[cd.dominant] || RELIGIONS.Neutral;
      const rect = svgRef.current.getBoundingClientRect();
      setTooltip({
        visible: true,
        x: event.clientX - rect.left + 14,
        y: event.clientY - rect.top - 10,
        content: {
          name: cd.name,
          religion: rel.label,
          pct: cd.dominantPct,
          color: rel.color,
          border: rel.borderColor
        }
      });
    } else {
      setTooltip(t => ({ ...t, visible: false }));
    }
  }

  function handleMouseOut() {
    setHoveredCountry(null);
    setTooltip(t => ({ ...t, visible: false }));
  }

  function handleClick(event, d) {
    const cd = getCD(NUM_TO_ISO3[d.id]);
    if (cd) setSelectedCountry(cd);
  }

  // Mount: fetch world data + set up ResizeObserver
  useEffect(() => {
    const container = containerRef.current;
    let resizeObserver;

    fetch('/world-110m.json')
      .then(r => r.json())
      .then(data => {
        worldDataRef.current = data;
        const w = container.clientWidth;
        const h = container.clientHeight;
        d3.select(svgRef.current).attr('width', w).attr('height', h);
        draw(w, h);
      })
      .catch(e => console.error('Failed to load world-110m.json', e));

    resizeObserver = new ResizeObserver(entries => {
      const { width: w, height: h } = entries[0].contentRect;
      d3.select(svgRef.current).attr('width', w).attr('height', h);
      draw(w, h);
    });
    resizeObserver.observe(container);

    return () => resizeObserver.disconnect();
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // Re-apply fill whenever data or filters change (no full redraw needed)
  useEffect(() => {
    renderFill();
  }, [countriesData, selectedRegion, highlightedReligion]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <div ref={containerRef} className="map-container">
      <svg ref={svgRef} />

      {displayZoom > 1.05 && (
        <div className="zoom-controls">
          <button className="zoom-reset" onClick={resetZoom} title="Reset zoom">
            ⊡ Reset
          </button>
          <span className="zoom-level">{displayZoom.toFixed(1)}×</span>
        </div>
      )}

      {tooltip.visible && (
        <div className="tooltip" style={{ left: tooltip.x, top: tooltip.y }}>
          <div className="tooltip-name">{tooltip.content.name}</div>
          <div className="tooltip-religion">
            <span
              className="swatch"
              style={{
                background: tooltip.content.color,
                outline: `1px solid ${tooltip.content.border}`
              }}
            />
            {tooltip.content.religion} · {tooltip.content.pct}%
          </div>
          <div className="tooltip-hint">Click for full breakdown</div>
        </div>
      )}
    </div>
  );
}
