export const prerender = false;

export async function load({ fetch }) {
  const [globalRes, countriesRes, regionsRes] = await Promise.all([
    fetch('/global_totals.json'),
    fetch('/countries.json'),
    fetch('/regions.json')
  ]);

  const [globalTotals, countries, regions] = await Promise.all([
    globalRes.json(),
    countriesRes.json(),
    regionsRes.json()
  ]);

  return { globalTotals, countries, regions };
}
