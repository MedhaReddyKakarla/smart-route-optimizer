# Smart Route Optimizer

A full-stack route planning application using custom Dijkstra and A* implementations, OpenStreetMap road data, FastAPI and React.

## Features

- Interactive OpenStreetMap route selection
- Dijkstra and A* shortest-path algorithms
- Algorithm comparison and visited-node statistics
- Location search through a backend Nominatim proxy
- Shortest-distance, fastest-time and simulated traffic modes
- Supported-area reporting and road-network snap-distance validation
- Responsive dark dashboard
- Regional supported-area boundary
- Median Dijkstra/A* comparison over repeated runs
- Up to three alternative routes
- Simulated road closures and recalculation

## Architecture

React/Vite calls FastAPI. FastAPI loads a cached OSMnx GraphML file once, converts the directed MultiDiGraph to weighted adjacency data, runs custom pathfinding algorithms, and returns route geometry and statistics.

## Installation

Requirements: Python 3.12 or newer, Node.js 24 or newer, Git, and an internet connection for the initial road-network download.

Clone the repository:

```sh
git clone https://github.com/MedhaReddyKakarla/smart-route-optimizer.git
cd smart-route-optimizer
python -m venv .venv
```

Activate the virtual environment. On macOS/Linux:

```sh
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the backend dependencies and start the API:

```sh
python -m pip install -r backend/requirements.txt
cd backend
python -m uvicorn main:app --reload
```

In a second terminal, start the frontend:

```sh
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173. API documentation is at http://127.0.0.1:8000/docs. If PowerShell blocks the `npm` script, use `npm.cmd` in its place.

## Configuration

The default configuration downloads and caches the Kukatpally road graph on first startup; later runs load the cached graph. The generated GraphML file is local and is not included in the repository. Backend settings listed in `.env.example` are read from the process environment; the backend does not automatically load a `.env` file. Frontend settings can be overridden with a Vite environment file such as `frontend/.env`, based on `frontend/.env.example`.

To download a graph for a different city or district, set the backend variables in the terminal where you will run Uvicorn. For example, from the `backend` directory on macOS/Linux:

```sh
export ROAD_NETWORK_MODE=place
export ROAD_NETWORK_REGION="Hyderabad, Telangana, India"
export ROAD_NETWORK_FILE=data/hyderabad.graphml
```

In Windows PowerShell:

```powershell
$env:ROAD_NETWORK_MODE = "place"
$env:ROAD_NETWORK_REGION = "Hyderabad, Telangana, India"
$env:ROAD_NETWORK_FILE = "data/hyderabad.graphml"
```

Then start the backend from the `backend` directory:

```sh
python -m uvicorn main:app --reload
```

Place mode may require several GB of memory on a full-city graph. The default remains the smaller generated Kukatpally graph.

## Actual geographical coverage

The default generated road network used for recorded verification contained 8,933 nodes and 23,172 edges. Its measured bounds were:

- South: 17.4678242
- North: 17.5217673
- West: 78.3713146
- East: 78.4278876

The supported area is also displayed as a rectangle on the map. Locations outside the current graph bounds are rejected with an HTTP 400 error. OpenStreetMap data may change, so a fresh download can have different bounds. A tested Charminar coordinate was outside the verification dataset and was rejected rather than snapping to a distant road.

Full Hyderabad coverage is optional and can be enabled with `ROAD_NETWORK_MODE=place`, but it was not downloaded during verification because it can require substantially more memory and disk space.

## API

- `GET /health`
- `GET /network`
- `GET /search?q=<query>`
- `POST /route`
- `POST /compare`

Example:

```json
{
  "source_lat": 17.4948,
  "source_lon": 78.3996,
  "destination_lat": 17.484,
  "destination_lon": 78.39,
  "algorithm": "dijkstra",
  "traffic": "medium",
  "optimization": "distance"
}
```

## Testing

```sh
cd backend
python -m pytest -q
cd ../frontend
npm run lint
npm run build
```

Current verification: 8 Pytest tests pass, frontend lint passes, and the production build succeeds.

## Benchmarks

Actual benchmark runs are recorded in [benchmark-results.csv](docs/benchmarks/benchmark-results.csv).

| Graph | Nodes | Dijkstra median | A* median | Correctness |
|---|---:|---:|---:|---|
| Deterministic grid | 100 | 0.0879 ms | 0.0996 ms | Yes |
| Deterministic grid | 484 | 0.4478 ms | 0.5081 ms | Yes |
| Deterministic grid | 1,024 | 0.9551 ms | 1.0934 ms | Yes |
| Deterministic grid | 5,041 | 5.5025 ms | 6.2426 ms | Yes |
| Kukatpally GraphML | 8,933 | 8.6068 ms | 7.6828 ms | Yes |

![Benchmark chart](docs/benchmarks/benchmark-chart.svg)

The real-network benchmark used 7 repeated runs and a NetworkX `length`-weighted reference. Results vary by run.

## Screenshots

![Dashboard route](docs/screenshots/dashboard-route-final.png)
![Algorithm comparison](docs/screenshots/dashboard-comparison-final.png)

## Data and licensing

Road data and map tiles are from OpenStreetMap and contributors. Use is subject to the OpenStreetMap terms and tile usage policy. Project source code is MIT licensed.
