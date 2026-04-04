import { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';
import { RELIGIONS, formatPop } from '../constants/religions.js';
import { useMap } from '../context/MapContext.jsx';

export default function GlobalBars() {
  const {
    globalData, selectedRegion, highlightedReligion,
    setHighlightedReligion, countriesData
  } = useMap();

  const canvasRef = useRef(null);
  const chartRef = useRef(null);
  const currentDataRef = useRef([]);

  function computeData(region, global, countries) {
    if (region === 'World') return global;

    const totals = {};
    let regionPop = 0;
    Object.values(countries).forEach(c => {
      if (c.region !== region) return;
      regionPop += c.population;
      c.breakdown.forEach(b => {
        totals[b.religion] = (totals[b.religion] || 0) + b.population;
      });
    });

    return Object.entries(totals)
      .map(([religion, population]) => ({
        religion,
        population,
        percentage: regionPop ? Math.round(population / regionPop * 1000) / 10 : 0,
        color: RELIGIONS[religion]?.color || '#888',
        borderColor: RELIGIONS[religion]?.borderColor || '#555'
      }))
      .sort((a, b) => b.population - a.population);
  }

  useEffect(() => {
    if (!canvasRef.current) return;

    const data = computeData(selectedRegion, globalData, countriesData);
    currentDataRef.current = data;

    if (!data.length) return;

    const labels = data.map(d => RELIGIONS[d.religion]?.label || d.religion);
    const values = data.map(d => d.population);
    const colors = data.map(d => RELIGIONS[d.religion]?.color || '#888');
    const borders = data.map(d => RELIGIONS[d.religion]?.borderColor || '#555');

    if (chartRef.current) {
      chartRef.current.data.labels = labels;
      chartRef.current.data.datasets[0].data = values;
      chartRef.current.data.datasets[0].backgroundColor = colors;
      chartRef.current.data.datasets[0].borderColor = borders;
      chartRef.current.update();
      return;
    }

    chartRef.current = new Chart(canvasRef.current, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data: values,
          backgroundColor: colors,
          borderColor: borders,
          borderWidth: 1,
          borderRadius: 2
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        onClick(event, elements) {
          if (!elements.length) {
            setHighlightedReligion(null);
            return;
          }
          const rel = currentDataRef.current[elements[0].index]?.religion;
          if (!rel) return;
          setHighlightedReligion(prev => prev === rel ? null : rel);
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label(ctx) {
                const d = currentDataRef.current[ctx.dataIndex];
                return ` ${formatPop(d.population)}  (${d.percentage}%)`;
              }
            },
            backgroundColor: '#1E1E1E',
            titleColor: '#F0EDE8',
            bodyColor: '#C8C5C0',
            borderColor: '#3A3A3A',
            borderWidth: 1
          }
        },
        scales: {
          x: {
            grid: { color: '#2A2A2A' },
            ticks: {
              color: '#9E9B96',
              font: { size: 10 },
              callback(val) { return formatPop(val); }
            },
            border: { color: '#2A2A2A' }
          },
          y: {
            grid: { display: false },
            ticks: { color: '#C8C5C0', font: { size: 11 } },
            border: { color: '#2A2A2A' }
          }
        }
      }
    });
  }, [globalData, selectedRegion, countriesData]);

  useEffect(() => {
    return () => {
      chartRef.current?.destroy();
      chartRef.current = null;
    };
  }, []);

  return (
    <div className="bars-wrapper">
      <div className="bars-title">
        {selectedRegion === 'World' ? 'Global' : selectedRegion} Religious Population
        {highlightedReligion && (
          <button className="clear-btn" onClick={() => setHighlightedReligion(null)}>
            × Clear filter
          </button>
        )}
      </div>
      <div className="chart-area">
        <canvas ref={canvasRef} />
      </div>
    </div>
  );
}
