<script>
  import { onMount, onDestroy } from 'svelte';
  import Chart from 'chart.js/auto';
  import { RELIGIONS, formatPop } from '$lib/constants/religions.js';
  import { selectedCountry } from '$lib/stores/mapStore.js';

  let country = null;
  let canvasEl;
  let chart = null;

  const unsub = selectedCountry.subscribe(v => {
    country = v;
    if (v) buildChart();
    else destroyChart();
  });

  function buildChart() {
    if (!canvasEl || !country) return;
    destroyChart();

    const labels = country.breakdown.map(b => RELIGIONS[b.religion]?.label || b.religion);
    const values = country.breakdown.map(b => b.pct);
    const colors = country.breakdown.map(b => RELIGIONS[b.religion]?.color || '#888');
    const borders = country.breakdown.map(b => RELIGIONS[b.religion]?.borderColor || '#555');

    chart = new Chart(canvasEl, {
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
  }

  function destroyChart() {
    chart?.destroy();
    chart = null;
  }

  onMount(() => { if (country) buildChart(); });
  onDestroy(() => { unsub(); destroyChart(); });

  $: dominantRel = country ? (RELIGIONS[country.dominant] || RELIGIONS.Neutral) : null;
</script>

{#if country}
  <div class="card">
    <div class="card-header">
      <div>
        <div class="country-name">{country.name}</div>
        <div class="meta-row">
          <span class="region-badge">{country.region}</span>
          {#if country.contested}
            <span class="contested-badge">Contested</span>
          {/if}
        </div>
      </div>
      <button class="close-btn" on:click={() => selectedCountry.set(null)} aria-label="Close">×</button>
    </div>

    <div class="pop-row">
      <span class="pop-label">Population</span>
      <span class="pop-value">{formatPop(country.population)}</span>
    </div>

    <div class="dominant-row">
      <span
        class="dom-swatch"
        style="background:{dominantRel.color}; outline: 1px solid {dominantRel.borderColor}"
      ></span>
      <span class="dom-name">{dominantRel.label}</span>
      <span class="dom-pct">{country.dominantPct}%</span>
    </div>

    <!-- Stacked bar -->
    <div class="stacked-bar">
      {#each country.breakdown as b}
        <div
          class="stack-segment"
          style="width:{b.pct}%; background:{RELIGIONS[b.religion]?.color || '#888'}; outline: 1px solid {RELIGIONS[b.religion]?.borderColor || '#555'}"
          title="{RELIGIONS[b.religion]?.label || b.religion}: {b.pct}%"
        ></div>
      {/each}
    </div>

    <!-- Chart -->
    <div class="chart-area">
      <canvas bind:this={canvasEl}></canvas>
    </div>

    <!-- Breakdown list -->
    <div class="breakdown-list">
      {#each country.breakdown as b}
        <div class="breakdown-row">
          <span
            class="swatch"
            style="background:{RELIGIONS[b.religion]?.color || '#888'}; outline: 1px solid {RELIGIONS[b.religion]?.borderColor || '#555'}"
          ></span>
          <span class="rel-name">{RELIGIONS[b.religion]?.label || b.religion}</span>
          <span class="rel-pct">{b.pct}%</span>
          <span class="rel-pop">{formatPop(b.population)}</span>
        </div>
      {/each}
    </div>
  </div>
{/if}

<style>
  .card {
    position: absolute;
    inset: 0;
    background: #161616;
    border-left: 1px solid #2A2A2A;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
    z-index: 10;
  }

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    padding: 16px 16px 10px;
    border-bottom: 1px solid #2A2A2A;
    flex-shrink: 0;
  }

  .country-name {
    font-size: 18px;
    font-weight: 700;
    color: #F0EDE8;
    line-height: 1.2;
  }

  .meta-row {
    display: flex;
    gap: 6px;
    margin-top: 4px;
    flex-wrap: wrap;
  }

  .region-badge {
    font-size: 10px;
    background: #2A2A2A;
    color: #9E9B96;
    padding: 2px 7px;
    border-radius: 10px;
    border: 1px solid #3A3A3A;
  }

  .contested-badge {
    font-size: 10px;
    background: #3A2A10;
    color: #E8900A;
    padding: 2px 7px;
    border-radius: 10px;
    border: 1px solid #5A4010;
  }

  .close-btn {
    background: none;
    border: 1px solid #3A3A3A;
    color: #9E9B96;
    width: 26px;
    height: 26px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 16px;
    line-height: 1;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .close-btn:hover { background: #2A2A2A; color: #F0EDE8; }

  .pop-row {
    display: flex;
    justify-content: space-between;
    padding: 10px 16px;
    font-size: 12px;
    flex-shrink: 0;
  }
  .pop-label { color: #9E9B96; }
  .pop-value { color: #F0EDE8; font-weight: 600; }

  .dominant-row {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 0 16px 10px;
    flex-shrink: 0;
  }

  .dom-swatch {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  .dom-name {
    font-size: 13px;
    color: #F0EDE8;
    font-weight: 600;
    flex: 1;
  }

  .dom-pct {
    font-size: 13px;
    color: #9E9B96;
  }

  .stacked-bar {
    display: flex;
    height: 8px;
    margin: 0 16px 12px;
    border-radius: 4px;
    overflow: hidden;
    flex-shrink: 0;
  }

  .stack-segment {
    height: 100%;
    min-width: 2px;
  }

  .chart-area {
    flex-shrink: 0;
    height: 180px;
    padding: 0 8px;
    position: relative;
  }

  .breakdown-list {
    padding: 8px 16px 16px;
    flex-shrink: 0;
  }

  .breakdown-row {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 5px 0;
    border-bottom: 1px solid #1E1E1E;
    font-size: 12px;
  }

  .swatch {
    width: 10px;
    height: 10px;
    border-radius: 2px;
    flex-shrink: 0;
  }

  .rel-name {
    flex: 1;
    color: #C8C5C0;
  }

  .rel-pct {
    color: #F0EDE8;
    font-weight: 600;
    min-width: 36px;
    text-align: right;
  }

  .rel-pop {
    color: #9E9B96;
    min-width: 44px;
    text-align: right;
  }
</style>
