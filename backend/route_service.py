import math
import time

import osmnx as ox

from algorithms.astar import astar, geo_heuristic
from algorithms.dijkstra import dijkstra
from map_loader import load_graph
from road_graph import convert_graph


graph = load_graph()

coordinates = {
    node: (data["y"], data["x"])
    for node, data in graph.nodes(data=True)
}

min_lat = min(point[0] for point in coordinates.values())
max_lat = max(point[0] for point in coordinates.values())
min_lon = min(point[1] for point in coordinates.values())
max_lon = max(point[1] for point in coordinates.values())
MAX_SNAP_METERS = 1000


def validate_location(lat, lon):
    if not (min_lat <= lat <= max_lat and min_lon <= lon <= max_lon):
        raise ValueError("Location is outside the supported area")
    if not (math.isfinite(lat) and math.isfinite(lon)):
        raise ValueError("Latitude and longitude must be valid numbers")
    return True


def haversine_meters(lat1, lon1, lat2, lon2):
    radius = 6371009
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * radius * math.asin(min(1, math.sqrt(a)))


def nearest_node(lat, lon):
    node = ox.distance.nearest_nodes(graph, X=lon, Y=lat)
    node_lat, node_lon = coordinates[node]
    distance = haversine_meters(lat, lon, node_lat, node_lon)
    if distance > MAX_SNAP_METERS:
        raise ValueError(
            f"Location is more than {MAX_SNAP_METERS} m from the road network"
        )
    return node


def calculate_route(source_lat, source_lon,
                    destination_lat, destination_lon,
                    algorithm, traffic="medium",
                    optimization="distance",
                    blocked_edges=None):
    validate_location(source_lat, source_lon)
    validate_location(destination_lat, destination_lon)

    source = nearest_node(source_lat, source_lon)
    destination = nearest_node(destination_lat, destination_lon)

    if source == destination:
        point = coordinates[source]
        return {
            "algorithm": algorithm,
            "distance_km": 0.0,
            "estimated_time_minutes": 0.0,
            "execution_time_ms": 0.0,
            "visited_nodes": 0,
            "path_nodes": 1,
            "source": point,
            "destination": point,
            "route": [point],
            "path": [source],
            "traffic": traffic,
            "optimization": optimization,
        }

    adjacency = convert_graph(graph, traffic=traffic, optimization=optimization)
    if blocked_edges:
        blocked = {tuple(edge) for edge in blocked_edges}
        adjacency = {
            u: [(v, weight) for v, weight in edges if (u, v) not in blocked]
            for u, edges in adjacency.items()
        }

    start = time.perf_counter()
    if algorithm == "dijkstra":
        path, distance, visited = dijkstra(
            adjacency, source, destination, return_stats=True
        )
    elif algorithm == "astar":
        heuristic_fn = (
            (lambda node, goal, coords: 0)
            if optimization in ("time", "traffic")
            else geo_heuristic
        )
        path, distance, visited = astar(
            adjacency, source, destination,
            coordinates, heuristic_fn, return_stats=True
        )
    else:
        raise ValueError("Invalid algorithm")

    execution_time = (time.perf_counter() - start) * 1000
    if not path or not math.isfinite(distance):
        raise ValueError("No route found")

    route_coordinates = [coordinates[source]]
    route_distance_meters = 0.0
    for u, v in zip(path, path[1:]):
        candidates = list(graph[u][v].values())
        chosen_edge = min(candidates, key=lambda edge: float(edge.get("length", 0.0)))
        route_distance_meters += float(chosen_edge.get("length", 0.0))

        if "geometry" in chosen_edge:
            points = [
                (y, x)
                for x, y in chosen_edge["geometry"].coords
            ]
            if math.dist(points[-1], coordinates[u]) < math.dist(
                points[0], coordinates[u]
            ):
                points.reverse()
            route_coordinates.extend(points)
        else:
            route_coordinates.append(coordinates[v])

    distance_km = route_distance_meters / 1000
    estimated_minutes = (
        distance / 60.0
        if optimization in ("time", "traffic")
        else distance_km / 30 * 60
    )

    return {
        "algorithm": algorithm,
        "distance_km": round(distance_km, 3),
        "estimated_time_minutes": round(estimated_minutes, 2),
        "execution_time_ms": round(execution_time, 4),
        "visited_nodes": visited,
        "path_nodes": len(path),
        "source": coordinates[source],
        "destination": coordinates[destination],
        "route": route_coordinates,
        "path": path,
        "traffic": traffic,
        "optimization": optimization,
    }


def calculate_alternative_routes(source_lat, source_lon,
                                 destination_lat, destination_lon,
                                 algorithm="dijkstra", traffic="medium",
                                 optimization="distance", limit=3):
    routes = []
    blocked = []
    seen_paths = set()

    for _ in range(limit):
        try:
            route = calculate_route(
                source_lat, source_lon,
                destination_lat, destination_lon,
                algorithm, traffic, optimization, blocked,
            )
        except ValueError:
            break

        path_key = tuple(route["path"])
        if path_key not in seen_paths:
            seen_paths.add(path_key)
            routes.append(route)

        path = route["path"]
        if len(path) < 2:
            break
        middle = len(path) // 2
        edge = [path[middle - 1], path[middle]]
        if edge in blocked:
            break
        blocked.append(edge)

    return routes
