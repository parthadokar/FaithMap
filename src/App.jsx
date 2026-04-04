import { useEffect } from 'react';
import { MapProvider, useMap } from './context/MapContext.jsx';
import Header from './components/Header.jsx';
import WorldMap from './components/WorldMap.jsx';
import GlobalBars from './components/GlobalBars.jsx';
import CountryCard from './components/CountryCard.jsx';
import RegionFilter from './components/RegionFilter.jsx';

function AppInner() {
  const { setGlobalData, setCountriesData, selectedCountry } = useMap();

  useEffect(() => {
    Promise.all([
      fetch('/global_totals.json').then(r => r.json()),
      fetch('/countries.json').then(r => r.json()),
    ]).then(([globalTotals, countries]) => {
      setGlobalData(globalTotals);
      setCountriesData(countries);
    });
  }, []);

  return (
    <div className="layout">
      <Header />
      <div className="main">
        <div className="map-panel">
          <WorldMap />
        </div>
        <div className="side-panel">
          <RegionFilter />
          <div className="content-area">
            <GlobalBars />
            {selectedCountry && <CountryCard />}
          </div>
        </div>
      </div>
      <footer>
        Source: Pew Research Center&apos;s Global Religious Futures project.
        Pew Research Center bears no responsibility for the analyses or interpretations of the data presented here.
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <MapProvider>
      <AppInner />
    </MapProvider>
  );
}
