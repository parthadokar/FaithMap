<script>
  import { onMount, onDestroy, afterUpdate } from 'svelte';
  import Chart from 'chart.js/auto';
  import { RELIGIONS, formatPop } from '$lib/constants/religions.js';
  import {
    globalData,
    selectedRegion,
    highlightedReligion,
    countriesData
  } from '$lib/stores/mapStore.js';

  let canvasEl;
  let chart = null;
  let global = [];
  let region = 'World';
  let countries = {};
  let activeReligion = null;

  const unsubGlobal = globalData.subscribe(v => { global = v; rebuildChart(); });
  const unsubRegion = selectedRegion.subscribe(v => { region = v; rebuildChart(); });
  const unsubCountries = countriesData.subscribe(v => { countries = v; });
  const unsubHL = highlightedReligion.subscribe(v => { activeReligion = v; });

  function getRegionData() {
    if (region === 'World') return global;

    // Aggregate from countries for the selected region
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

  function rebuildChart() {
    if (!canvasEl) return;
    const data = getRegionData();
    if (!data.length) return;

    const labels = data.map(d => (RELIGIONS[d.religion]?.label || d.religion));
    const values = data.map(d => d.population);
    const colors = data.map(d => RELIGIONS[d.religion]?.color || '#888');
    const borders = data.map(d => RELIGIONS[d.religion]?.borderColor || '#555');

    if (chart) {
      chart.data.labels = labels;
      chart.data.datasets[0].data = values;
      chart.data.datasets[0].backgroundColor = colors;
      chart.data.datasets[0].borderColor = borders;
      chart.data.datasets[0]._religions = data.map(d => d.religion);
      chart.update();
      return;
    }

    chart = new Chart(canvasEl, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          data: values,
          backgroundColor: colors,
          borderColor: borders,
          borderWidth: 1,
          borderRadius: 2,
          _religions: data.map(d => d.religion)
        }]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        onClick(event, elements) {
          if (!elements.length) {
            highlightedReligion.set(null);
            return;
          }
          const idx = elements[0].index;
          const rel = getRegionData()[idx]?.religion;
          if (!rel) return;
          const current = activeReligion;
          highlightedReligion.set(current === rel ? null : rel);
        },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label(ctx) {
                const d = getRegionData()[ctx.dataIndex];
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
  }

  onMount(() => { rebuildChart(); });

  onDestroy(() => {
    unsubGlobal(); unsubRegion(); unsubCountries(); unsubHL();
    chart?.destroy();
  });
</script>

<div class="bars-wrapper">
  <div class="bars-title">
    {region === 'World' ? 'Global' : region} Religious Population
    {#if activeReligion}
      <button class="clear-btn" on:click={() => highlightedReligion.set(null)}>
        × Clear filter
      </button>
    {/if}
  </div>
  <div class="chart-area">
    <canvas bind:this={canvasEl}></canvas>
  </div>
</div>

<style>
  .bars-wrapper {
    display: flex;
    flex-direction: column;
    height: 100%;
    padding: 12px 0 0;
  }

  .bars-title {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #9E9B96;
    padding: 0 16px 8px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .clear-btn {
    background: none;
    border: 1px solid #3A3A3A;
    color: #9E9B96;
    font-size: 10px;
    padding: 2px 7px;
    border-radius: 4px;
    cursor: pointer;
  }
  .clear-btn:hover {
    background: #2A2A2A;
    color: #F0EDE8;
  }

  .chart-area {
    flex: 1;
    min-height: 0;
    padding: 0 8px 12px;
    position: relative;
  }

  canvas {
    width: 100% !important;
    height: 100% !important;
  }
</style>
