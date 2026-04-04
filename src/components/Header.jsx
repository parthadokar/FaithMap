import { useMap } from '../context/MapContext.jsx';
import { formatPop } from '../constants/religions.js';

export default function Header() {
  const { globalData, countriesData } = useMap();

  const totalPop = globalData.reduce((s, d) => s + d.population, 0);
  const countryCount = Object.keys(countriesData).length;

  return (
    <header className="header">
      <div className="header-left">
        <span className="site-name">FaithMap</span>
        <span className="subtitle">World Religion Population · Source: Pew Research Center</span>
      </div>
      <div className="header-right">
        <span className="stat">
          <span className="stat-value">{formatPop(totalPop)}</span>
          <span className="stat-label">covered</span>
        </span>
        <span className="divider">·</span>
        <span className="stat">
          <span className="stat-value">{countryCount}</span>
          <span className="stat-label">countries</span>
        </span>
      </div>
    </header>
  );
}
