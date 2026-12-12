from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Literal
import os
import requests
from functools import lru_cache
import statistics

from route_service import calculate_route, calculate_alternative_routes, graph


app = FastAPI(
    title="Smart Route Optimizer",
    description="Route optimization using Dijkstra and A*",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)


class RouteRequest(BaseModel):
    source_lat: float = Field(ge=-90, le=90)
    source_lon: float = Field(ge=-180, le=180)
    destination_lat: float = Field(ge=-90, le=90)
    destination_lon: float = Field(ge=-180, le=180)
    algorithm: Literal["dijkstra", "astar"] = "dijkstra"
    traffic: Literal["low", "medium", "heavy"] = "medium"
    optimization: Literal["distance", "time", "traffic"] = "distance"
    blocked_edges: list[list[int]] = Field(default_factory=list)
    benchmark_runs: int = Field(default=1, ge=1, le=20)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Route Optimizer",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "graph_loaded": graph is not None,
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
    }


@app.get("/network")
def network():
    coordinates = [
        (data["y"], data["x"])
        for _, data in graph.nodes(data=True)
    ]
    lats = [point[0] for point in coordinates]
    lons = [point[1] for point in coordinates]
    return {
        "area": os.getenv("ROAD_NETWORK_REGION", "Kukatpally, Hyderabad"),
        "bounds": {
            "south": min(lats),
            "north": max(lats),
            "west": min(lons),
            "east": max(lons),
        },
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges()
    }


@app.post("/route")
def get_route(request: RouteRequest):
    try:
        return calculate_route(
            request.source_lat,
            request.source_lon,
            request.destination_lat,
            request.destination_lon,
            request.algorithm,
            request.traffic,
            request.optimization,
            request.blocked_edges,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/compare")
def compare_routes(request: RouteRequest):
    try:
        dijkstra_runs = []
        astar_runs = []
        for _ in range(request.benchmark_runs):
            dijkstra_runs.append(calculate_route(
                request.source_lat, request.source_lon,
                request.destination_lat, request.destination_lon,
                "dijkstra", request.traffic, request.optimization,
                request.blocked_edges,
            ))
            astar_runs.append(calculate_route(
                request.source_lat, request.source_lon,
                request.destination_lat, request.destination_lon,
                "astar", request.traffic, request.optimization,
                request.blocked_edges,
            ))

        dijkstra_result = dijkstra_runs[-1].copy()
        astar_result = astar_runs[-1].copy()
        dijkstra_result["median_execution_time_ms"] = round(
            statistics.median(
                item["execution_time_ms"] for item in dijkstra_runs
            ), 4
        )
        astar_result["median_execution_time_ms"] = round(
            statistics.median(
                item["execution_time_ms"] for item in astar_runs
            ), 4
        )
        dijkstra_result["benchmark_runs"] = request.benchmark_runs
        astar_result["benchmark_runs"] = request.benchmark_runs
        faster = (
            "dijkstra"
            if dijkstra_result["median_execution_time_ms"]
            <= astar_result["median_execution_time_ms"]
            else "astar"
        )
        difference = abs(
            dijkstra_result["median_execution_time_ms"]
            - astar_result["median_execution_time_ms"]
        )

        return {
            "dijkstra": dijkstra_result,
            "astar": astar_result,
            "faster_algorithm": faster,
            "performance_difference_ms": round(difference, 4),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.post("/alternatives")
def alternative_routes(request: RouteRequest):
    try:
        routes = calculate_alternative_routes(
            request.source_lat,
            request.source_lon,
            request.destination_lat,
            request.destination_lon,
            request.algorithm,
            request.traffic,
            request.optimization,
            limit=3,
        )
        return {"routes": routes}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@lru_cache(maxsize=128)
def geocode(query: str):
    if not query or len(query.strip()) < 3:
        return []
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={
                "q": query.strip(),
                "format": "json",
                "addressdetails": 1,
                "limit": 5,
                "viewbox": "78.1,17.7,78.7,17.2",
                "bounded": 0,
            },
            headers={
                "User-Agent": os.getenv(
                    "NOMINATIM_USER_AGENT",
                    "SmartRouteOptimizer/1.0 (local development)",
                )
            },
            timeout=8,
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return []


@app.get("/search")
def search_location(q: str):
    results = geocode(q)
    if not results:
        raise HTTPException(
            status_code=502,
            detail="Location search is unavailable. Use map selection or try again.",
        )
    return [
        {
            "name": item["display_name"],
            "lat": float(item["lat"]),
            "lon": float(item["lon"]),
        }
        for item in results
    ]