import { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';
import { RELIGIONS, formatPop } from '../constants/religions.js';
import { useMap } from '../context/MapContext.jsx';

export default function CountryCard() {
  const { selectedCountry, setSelectedCountry } = useMap();
  const canvasRef = useRef(null);
  const chartRef = useRef(null);

  useEffect(() => {
    if (!selectedCountry || !canvasRef.current) return;

    chartRef.current?.destroy();
    chartRef.current = null;

    const country = selectedCountry;
    const labels = country.breakdown.map(b => RELIGIONS[b.religion]?.label || b.religion);
    const values = country.breakdown.map(b => b.pct);
    const colors = country.breakdown.map(b => RELIGIONS[b.religion]?.color || '#888');
    const borders = country.breakdown.map(b => RELIGIONS[b.religion]?.borderColor || '#555');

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
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label(ctx) {
                const b = country.breakdown[ctx.dataIndex];
                return ` ${b.pct}%  ·  ${formatPop(b.population)}`;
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
            max: 100,
            grid: { color: '#2A2A2A' },
            ticks: { color: '#9E9B96', font: { size: 10 }, callback: v => v + '%' },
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

    return () => {
      chartRef.current?.destroy();
      chartRef.current = null;
    };
  }, [selectedCountry]);

  if (!selectedCountry) return null;

  const dominantRel = RELIGIONS[selectedCountry.dominant] || RELIGIONS.Neutral;

  return (
    <div className="card">
      <div className="card-header">
        <div>
          <div className="country-name">{selectedCountry.name}</div>
          <div className="meta-row">
            <span className="region-badge">{selectedCountry.region}</span>
            {selectedCountry.contested && (
              <span className="contested-badge">Contested</span>
            )}
          </div>
        </div>
        <button className="close-btn" onClick={() => setSelectedCountry(null)} aria-label="Close">
          ×
        </button>
      </div>

      <div className="pop-row">
        <span className="pop-label">Population</span>
        <span className="pop-value">{formatPop(selectedCountry.population)}</span>
      </div>

      <div className="dominant-row">
        <span
          className="dom-swatch"
          style={{ background: dominantRel.color, outline: `1px solid ${dominantRel.borderColor}` }}
        />
        <span className="dom-name">{dominantRel.label}</span>
        <span className="dom-pct">{selectedCountry.dominantPct}%</span>
      </div>

      <div className="stacked-bar">
        {selectedCountry.breakdown.map(b => (
          <div
            key={b.religion}
            className="stack-segment"
            style={{
              width: `${b.pct}%`,
              background: RELIGIONS[b.religion]?.color || '#888',
              outline: `1px solid ${RELIGIONS[b.religion]?.borderColor || '#555'}`
            }}
            title={`${RELIGIONS[b.religion]?.label || b.religion}: ${b.pct}%`}
          />
        ))}
      </div>

      <div className="chart-area">
        <canvas ref={canvasRef} />
      </div>

      <div className="breakdown-list">
        {selectedCountry.breakdown.map(b => (
          <div key={b.religion} className="breakdown-row">
            <span
              className="swatch"
              style={{
                background: RELIGIONS[b.religion]?.color || '#888',
                outline: `1px solid ${RELIGIONS[b.religion]?.borderColor || '#555'}`
              }}
            />
            <span className="rel-name">{RELIGIONS[b.religion]?.label || b.religion}</span>
            <span className="rel-pct">{b.pct}%</span>
            <span className="rel-pop">{formatPop(b.population)}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
