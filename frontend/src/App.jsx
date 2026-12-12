import { useEffect, useState } from "react";
import {
  MapContainer, TileLayer, CircleMarker, Polyline, Popup, Rectangle,
  useMap, useMapEvents
} from "react-leaflet";
import axios from "axios";
import {
  ArrowUpDown, Clock3, Layers3, MapPin, Navigation,
  RotateCcw, Route, Timer, Search, GitCompareArrows, Ban
} from "lucide-react";
import "leaflet/dist/leaflet.css";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function MapClickHandler({ onSelect }) {
  useMapEvents({ click: (event) => onSelect([event.latlng.lat, event.latlng.lng]) });
  return null;
}

function MapController({ source, destination, route }) {
  const map = useMap();
  useEffect(() => {
    if (route?.length) {
      map.fitBounds(route.map(([lat, lon]) => [lat, lon]), { padding: [30, 30] });
    } else if (source && destination) {
      map.fitBounds([source, destination], { padding: [50, 50] });
    } else if (source) {
      map.setView(source, 15);
    }
  }, [map, source, destination, route]);
  return null;
}

function SearchBox({ label, value, onChange, onSearch, suggestions, onSelect, accent }) {
  return (
    <div className="search-group">
      <label>{label}</label>
      <div className="search-input">
        <Search size={16} />
        <input
          value={value}
          onChange={(event) => onChange(event.target.value)}
          onKeyDown={(event) => event.key === "Enter" && onSearch()}
          placeholder={`Search ${label.toLowerCase()}`}
        />
        <button type="button" onClick={onSearch} aria-label={`Search ${label}`}>Go</button>
      </div>
      {suggestions.length > 0 && (
        <div className="suggestions">
          {suggestions.map((item, index) => (
            <button type="button" key={`${item.lat}-${item.lon}-${index}`} onClick={() => onSelect(item)}>
              <MapPin size={14} style={{ color: accent }} />
              <span>{item.name}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

function App() {
  const [source, setSource] = useState([17.4948, 78.3996]);
  const [destination, setDestination] = useState([17.484, 78.39]);
  const [sourceQuery, setSourceQuery] = useState("");
  const [destinationQuery, setDestinationQuery] = useState("");
  const [sourceName, setSourceName] = useState("Selected map location");
  const [destinationName, setDestinationName] = useState("Selected map location");
  const [sourceSuggestions, setSourceSuggestions] = useState([]);
  const [destinationSuggestions, setDestinationSuggestions] = useState([]);
  const [selection, setSelection] = useState("source");
  const [algorithm, setAlgorithm] = useState("dijkstra");
  const [traffic, setTraffic] = useState("medium");
  const [optimization, setOptimization] = useState("distance");
  const [result, setResult] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [alternatives, setAlternatives] = useState([]);
  const [selectedAlternative, setSelectedAlternative] = useState(null);
  const [blockedEdges, setBlockedEdges] = useState([]);
  const [network, setNetwork] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    axios.get(`${API_URL}/network`).then(({ data }) => setNetwork(data)).catch(() => {});
  }, []);

  function selectMapLocation(location) {
    if (selection === "source") {
      setSource(location); setSourceName("Selected map location"); setSourceQuery("");
      setSelection("destination");
    } else {
      setDestination(location); setDestinationName("Selected map location"); setDestinationQuery("");
    }
    setResult(null); setComparison(null); setError("");
  }

  async function searchLocation(kind) {
    const query = kind === "source" ? sourceQuery : destinationQuery;
    if (query.trim().length < 3) return;
    try {
      const { data } = await axios.get(`${API_URL}/search`, { params: { q: query } });
      if (kind === "source") setSourceSuggestions(data);
      else setDestinationSuggestions(data);
    } catch (err) {
      setError(err.response?.data?.detail || "Location search is unavailable.");
    }
  }

  function selectSearchResult(kind, item) {
    const location = [item.lat, item.lon];
    if (kind === "source") {
      setSource(location); setSourceName(item.name); setSourceQuery(item.name); setSourceSuggestions([]);
    } else {
      setDestination(location); setDestinationName(item.name); setDestinationQuery(item.name); setDestinationSuggestions([]);
    }
  }

  function swapLocations() {
    setSource(destination); setDestination(source);
    setSourceName(destinationName); setDestinationName(sourceName);
    setSourceQuery(destinationName); setDestinationQuery(sourceName);
  }

  async function loadAlternatives() {
    if (!source || !destination) {
      setError("Please select both locations.");
      return;
    }
    setLoading(true); setError("");
    try {
      const { data } = await axios.post(`${API_URL}/alternatives`, {
        source_lat: source[0], source_lon: source[1],
        destination_lat: destination[0], destination_lon: destination[1],
        algorithm, traffic, optimization, blocked_edges: blockedEdges
      });
      setAlternatives(data.routes);
      setSelectedAlternative(null);
    } catch (err) {
      setError(err.response?.data?.detail || "Alternative routes are unavailable.");
    } finally {
      setLoading(false);
    }
  }

  function blockMiddleRoad() {
    const path = result?.path;
    if (!path || path.length < 2) {
      setError("Find a route before blocking a road segment.");
      return;
    }
    const index = Math.floor(path.length / 2);
    const edge = [path[index - 1], path[index]];
    if (!blockedEdges.some((item) => item[0] === edge[0] && item[1] === edge[1])) {
      setBlockedEdges([...blockedEdges, edge]);
      setError("Road segment added to closures. Recalculate the route.");
    }
  }

  function resetClosures() {
    setBlockedEdges([]);
    setError("Simulated road closures cleared.");
  }

  function resetRoute() {
    setSource(null); setDestination(null); setResult(null); setComparison(null);
    setAlternatives([]); setSelectedAlternative(null); setBlockedEdges([]);
    setSourceName(""); setDestinationName(""); setSourceQuery(""); setDestinationQuery("");
    setError(""); setSelection("source");
  }

  async function runRequest(compare = false) {
    if (!source || !destination) { setError("Please select both locations."); return; }
    setLoading(true); setError(""); setResult(null); if (!compare) setComparison(null);
    const payload = {
      source_lat: source[0], source_lon: source[1],
      destination_lat: destination[0], destination_lon: destination[1],
      algorithm, traffic, optimization, blocked_edges: blockedEdges,
      benchmark_runs: compare ? 7 : 1
    };
    try {
      if (compare) {
        const { data } = await axios.post(`${API_URL}/compare`, payload);
        setComparison(data);
        setResult(data.dijkstra);
      } else {
        const { data } = await axios.post(`${API_URL}/route`, payload);
        setResult(data);
      }
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Unable to calculate route.");
    } finally { setLoading(false); }
  }

  const displayedRoute = selectedAlternative?.route
    || comparison?.[algorithm]?.route
    || result?.route;

  return (
    <div className="app">
      <header className="header">
        <div className="brand"><Route size={30} /><div><h1>Smart Route Optimizer</h1><p>Intelligent pathfinding system</p></div></div>
        <span className="area-label"><MapPin size={16} />{network?.area || "Loading supported area..."}</span>
      </header>
      <main className="workspace">
        <aside className="sidebar">
          <h2>Plan your route</h2>
          <p className="subtitle">Search for places or click directly on the map.</p>
          <SearchBox label="Source" value={sourceQuery} onChange={setSourceQuery} onSearch={() => searchLocation("source")} suggestions={sourceSuggestions} onSelect={(item) => selectSearchResult("source", item)} accent="#22c55e" />
          <button className="swap-button" type="button" onClick={swapLocations} disabled={!source || !destination}><ArrowUpDown size={16} /> Swap locations</button>
          <SearchBox label="Destination" value={destinationQuery} onChange={setDestinationQuery} onSearch={() => searchLocation("destination")} suggestions={destinationSuggestions} onSelect={(item) => selectSearchResult("destination", item)} accent="#ef4444" />

          <div className="field-row">
            <div><label className="field-label">Algorithm</label><select value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}><option value="dijkstra">Dijkstra</option><option value="astar">A*</option></select></div>
            <div><label className="field-label">Optimize</label><select value={optimization} onChange={(e) => setOptimization(e.target.value)}><option value="distance">Shortest distance</option><option value="time">Fastest travel time</option><option value="traffic">Traffic-aware</option></select></div>
          </div>
          <label className="field-label">Simulated traffic</label>
          <select value={traffic} onChange={(e) => setTraffic(e.target.value)}><option value="low">Low traffic</option><option value="medium">Medium traffic</option><option value="heavy">Heavy traffic</option></select>

          <button className="primary-button" onClick={() => runRequest(false)} disabled={loading}><Navigation size={18} />{loading ? "Calculating..." : "Find Route"}</button>
          <button className="compare-button" onClick={() => runRequest(true)} disabled={loading}><GitCompareArrows size={18} />Compare Algorithms</button>
          <button className="alternative-button" onClick={loadAlternatives} disabled={loading}>Find Alternative Routes</button>
          <button className="reset-button" onClick={resetRoute} disabled={loading}><RotateCcw size={16} />Reset</button>
          <div className="closure-controls">
            <button type="button" onClick={blockMiddleRoad} disabled={loading}><Ban size={15} /> Block route segment</button>
            <button type="button" onClick={resetClosures} disabled={loading}>Clear closures</button>
          </div>
          {blockedEdges.length > 0 && (
            <p className="closure-count">{blockedEdges.length} simulated road segment(s) blocked</p>
          )}
          {error && <div className="error" role="alert">{error}</div>}

          {result && (
            <div className="results">
              <h3>Route information</h3>
              <div className="stat"><Route /><div><small>Distance</small><strong>{result.distance_km} km</strong></div></div>
              <div className="stat"><Clock3 /><div><small>Estimated time</small><strong>{result.estimated_time_minutes} min</strong></div></div>
              <div className="stat"><Timer /><div><small>Execution time</small><strong>{result.execution_time_ms} ms</strong></div></div>
              <div className="stat"><Layers3 /><div><small>Visited / path nodes</small><strong>{result.visited_nodes} / {result.path_nodes}</strong></div></div>
              <p className="note">Simulated traffic is used for routing estimates.</p>
            </div>
          )}
          {comparison && (
            <div className="comparison">
              <h3>Algorithm comparison</h3>
              <table><thead><tr><th>Metric</th><th>Dijkstra</th><th>A*</th></tr></thead><tbody>
                <tr><td>Distance</td><td>{comparison.dijkstra.distance_km} km</td><td>{comparison.astar.distance_km} km</td></tr>
                <tr><td>Median time</td><td>{comparison.dijkstra.median_execution_time_ms} ms</td><td>{comparison.astar.median_execution_time_ms} ms</td></tr>
                <tr><td>Visited</td><td>{comparison.dijkstra.visited_nodes}</td><td>{comparison.astar.visited_nodes}</td></tr>
              </tbody></table>
              <p className="faster-result">{comparison.faster_algorithm.toUpperCase()} was faster by {comparison.performance_difference_ms} ms</p>
              <div className="bar-chart" aria-label="Median execution time bar chart">
                <div><span>Dijkstra</span><i style={{ width: `${Math.max(5, comparison.dijkstra.median_execution_time_ms / Math.max(comparison.dijkstra.median_execution_time_ms, comparison.astar.median_execution_time_ms) * 100)}%` }} /></div>
                <div><span>A*</span><i style={{ width: `${Math.max(5, comparison.astar.median_execution_time_ms / Math.max(comparison.dijkstra.median_execution_time_ms, comparison.astar.median_execution_time_ms) * 100)}%` }} /></div>
              </div>
            </div>
          )}
          {alternatives.length > 0 && (
            <div className="alternatives">
              <h3>Alternative routes</h3>
              {alternatives.map((route, index) => (
                <button type="button" key={route.route[0].join("-") + index} onClick={() => setSelectedAlternative(route)}>
                  <strong>Route {index + 1}</strong>
                  <span>{route.distance_km} km · {route.estimated_time_minutes} min</span>
                </button>
              ))}
            </div>
          )}
        </aside>

        <section className="map-section">
          <MapContainer center={[17.4948, 78.3996]} zoom={14} className="map">
            <TileLayer url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' />
            {network?.bounds && (
              <Rectangle
                bounds={[
                  [network.bounds.south, network.bounds.west],
                  [network.bounds.north, network.bounds.east],
                ]}
                pathOptions={{ color: "#38bdf8", weight: 2, fillOpacity: 0.03, dashArray: "8 6" }}
              >
                <Popup>Supported routing area: {network.area}</Popup>
              </Rectangle>
            )}
            <MapClickHandler onSelect={selectMapLocation} />
            <MapController source={source} destination={destination} route={displayedRoute} />
            {source && <CircleMarker center={result?.source || source} radius={8} pathOptions={{ color: "white", fillColor: "#22c55e", fillOpacity: 1, weight: 3 }}><Popup>{sourceName}</Popup></CircleMarker>}
            {destination && <CircleMarker center={result?.destination || destination} radius={8} pathOptions={{ color: "white", fillColor: "#ef4444", fillOpacity: 1, weight: 3 }}><Popup>{destinationName}</Popup></CircleMarker>}
            {displayedRoute && <Polyline positions={displayedRoute} pathOptions={{ color: algorithm === "astar" ? "#a855f7" : "#2563eb", weight: 6, opacity: 0.9 }} />}
          </MapContainer>
          <div className="map-instruction">Click to select {selection}</div>
          <div className="map-legend"><span><i className="legend-source" /> Source</span><span><i className="legend-destination" /> Destination</span><span><i className="legend-route" /> Route</span></div>
        </section>
      </main>
    </div>
  );
}

export default App;
