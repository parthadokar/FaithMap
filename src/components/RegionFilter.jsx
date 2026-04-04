import { useMap } from '../context/MapContext.jsx';

const REGIONS = [
  'World',
  'Africa',
  'Americas',
  'Asia-Pacific',
  'Europe',
  'Middle East-North Africa'
];

export default function RegionFilter() {
  const { selectedRegion, setSelectedRegion } = useMap();

  return (
    <div className="region-filter">
      {REGIONS.map(r => (
        <button
          key={r}
          className={`pill${selectedRegion === r ? ' active' : ''}`}
          onClick={() => setSelectedRegion(r)}
        >
          {r}
        </button>
      ))}
    </div>
  );
}
