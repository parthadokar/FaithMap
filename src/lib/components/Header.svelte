<script>
  import { formatPop } from '$lib/constants/religions.js';
  import { globalData, countriesData } from '$lib/stores/mapStore.js';
  import { derived } from 'svelte/store';

  const stats = derived([globalData, countriesData], ([$global, $countries]) => {
    const totalPop = $global.reduce((s, d) => s + d.population, 0);
    const countryCount = Object.keys($countries).length;
    return { totalPop, countryCount };
  });
</script>

<header>
  <div class="left">
    <span class="site-name">FaithMap</span>
    <span class="subtitle">World Religion Population · Source: Pew Research Center</span>
  </div>
  <div class="right">
    <span class="stat">
      <span class="stat-value">{formatPop($stats.totalPop)}</span>
      <span class="stat-label">covered</span>
    </span>
    <span class="divider">·</span>
    <span class="stat">
      <span class="stat-value">{$stats.countryCount}</span>
      <span class="stat-label">countries</span>
    </span>
  </div>
</header>

<style>
  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    height: 44px;
    padding: 0 16px;
    background: #0F0F0F;
    border-bottom: 1px solid #2A2A2A;
    flex-shrink: 0;
    position: sticky;
    top: 0;
    z-index: 50;
  }

  .left {
    display: flex;
    align-items: baseline;
    gap: 12px;
  }

  .site-name {
    font-size: 15px;
    font-weight: 700;
    color: #F0EDE8;
    letter-spacing: -0.02em;
  }

  .subtitle {
    font-size: 11px;
    color: #6E6B66;
  }

  .right {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 11px;
  }

  .stat {
    display: flex;
    gap: 4px;
  }

  .stat-value {
    color: #F0EDE8;
    font-weight: 600;
  }

  .stat-label {
    color: #6E6B66;
  }

  .divider {
    color: #3A3A3A;
  }
</style>
