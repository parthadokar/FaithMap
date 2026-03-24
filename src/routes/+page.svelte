<script>
  import { onMount } from 'svelte';
  import '../app.css';
  import Header from '$lib/components/Header.svelte';
  import WorldMap from '$lib/components/WorldMap.svelte';
  import GlobalBars from '$lib/components/GlobalBars.svelte';
  import CountryCard from '$lib/components/CountryCard.svelte';
  import RegionFilter from '$lib/components/RegionFilter.svelte';
  import { globalData, countriesData } from '$lib/stores/mapStore.js';
  import { selectedCountry } from '$lib/stores/mapStore.js';

  export let data;

  onMount(() => {
    globalData.set(data.globalTotals);
    countriesData.set(data.countries);
  });

  let hasSelected = false;
  selectedCountry.subscribe(v => { hasSelected = v !== null; });
</script>

<div class="layout">
  <Header />

  <div class="main">
    <!-- Left: Map (65%) -->
    <div class="map-panel">
      <WorldMap />
    </div>

    <!-- Right: Controls + Charts (35%) -->
    <div class="side-panel">
      <RegionFilter />

      <div class="content-area">
        <GlobalBars />
        {#if hasSelected}
          <CountryCard />
        {/if}
      </div>
    </div>
  </div>

  <footer>
    Source: Pew Research Center's Global Religious Futures project.
    Pew Research Center bears no responsibility for the analyses or interpretations of the data presented here.
  </footer>
</div>

<style>
  .layout {
    display: flex;
    flex-direction: column;
    height: 100vh;
    overflow: hidden;
    background: #0F0F0F;
  }

  .main {
    display: flex;
    flex: 1;
    min-height: 0;
    overflow: hidden;
  }

  .map-panel {
    flex: 0 0 65%;
    min-width: 0;
    background: #1A2332;
    position: relative;
  }

  .side-panel {
    flex: 0 0 35%;
    min-width: 0;
    display: flex;
    flex-direction: column;
    background: #161616;
    border-left: 1px solid #2A2A2A;
    overflow: hidden;
  }

  .content-area {
    position: relative;
    flex: 1;
    min-height: 0;
    overflow: hidden;
  }

  footer {
    flex-shrink: 0;
    padding: 6px 16px;
    font-size: 10px;
    color: #4E4B46;
    background: #0F0F0F;
    border-top: 1px solid #1E1E1E;
    line-height: 1.4;
  }
</style>
