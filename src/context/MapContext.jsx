import { createContext, useContext, useState } from 'react';

const MapContext = createContext(null);

export function MapProvider({ children }) {
  const [selectedCountry, setSelectedCountry] = useState(null);
  const [selectedRegion, setSelectedRegion] = useState('World');
  const [hoveredCountry, setHoveredCountry] = useState(null);
  const [globalData, setGlobalData] = useState([]);
  const [countriesData, setCountriesData] = useState({});
  const [highlightedReligion, setHighlightedReligion] = useState(null);

  return (
    <MapContext.Provider value={{
      selectedCountry, setSelectedCountry,
      selectedRegion, setSelectedRegion,
      hoveredCountry, setHoveredCountry,
      globalData, setGlobalData,
      countriesData, setCountriesData,
      highlightedReligion, setHighlightedReligion,
    }}>
      {children}
    </MapContext.Provider>
  );
}

export function useMap() {
  return useContext(MapContext);
}
