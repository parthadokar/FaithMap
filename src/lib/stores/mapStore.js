import { writable } from 'svelte/store';

export const selectedCountry = writable(null);
export const selectedRegion = writable('World');
export const hoveredCountry = writable(null);
export const globalData = writable([]);
export const countriesData = writable({});
export const highlightedReligion = writable(null);
