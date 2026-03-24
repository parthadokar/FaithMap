<script>
  import { selectedRegion } from '$lib/stores/mapStore.js';

  const REGIONS = [
    'World',
    'Africa',
    'Americas',
    'Asia-Pacific',
    'Europe',
    'Middle East-North Africa'
  ];

  let active = 'World';
  const unsub = selectedRegion.subscribe(v => { active = v; });

  import { onDestroy } from 'svelte';
  onDestroy(() => unsub());

  function select(r) {
    selectedRegion.set(r);
  }
</script>

<div class="region-filter">
  {#each REGIONS as r}
    <button
      class="pill"
      class:active={active === r}
      on:click={() => select(r)}
    >
      {r}
    </button>
  {/each}
</div>

<style>
  .region-filter {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    padding: 12px 16px 10px;
    border-bottom: 1px solid #2A2A2A;
    flex-shrink: 0;
  }

  .pill {
    background: none;
    border: 1px solid #3A3A3A;
    color: #9E9B96;
    font-size: 11px;
    padding: 4px 10px;
    border-radius: 20px;
    cursor: pointer;
    white-space: nowrap;
    transition: background 0.12s, color 0.12s;
  }

  .pill:hover {
    background: #2A2A2A;
    color: #F0EDE8;
  }

  .pill.active {
    background: #2E2E2E;
    border-color: #686560;
    color: #F0EDE8;
    font-weight: 600;
  }
</style>
