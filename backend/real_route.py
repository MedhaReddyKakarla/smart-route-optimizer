import osmnx as ox
import time
import folium

from map_loader import load_graph, DATA_DIR
from road_graph import convert_graph
from algorithms.dijkstra import dijkstra
from algorithms.astar import astar, geo_heuristic


graph = load_graph()
adjacency = convert_graph(graph)

coordinates = {
    node: (data["y"], data["x"])
    for node, data in graph.nodes(data=True)
}

source_location = (17.4948, 78.3996)
destination_location = (17.4840, 78.3900)

source = ox.distance.nearest_nodes(
    graph,
    X=source_location[1],
    Y=source_location[0]
)

destination = ox.distance.nearest_nodes(
    graph,
    X=destination_location[1],
    Y=destination_location[0]
)

start = time.perf_counter()

path1, distance1 = dijkstra(
    adjacency, source, destination
)

time1 = (time.perf_counter() - start) * 1000

start = time.perf_counter()

path2, distance2 = astar(
    adjacency, source, destination,
    coordinates, geo_heuristic
)

time2 = (time.perf_counter() - start) * 1000

if not path1 or not path2:
    print("No route found")
    raise SystemExit

print("\n--- Dijkstra Algorithm ---")
print(f"Distance: {distance1 / 1000:.2f} km")
print(f"Execution time: {time1:.4f} ms")
print("Path nodes:", len(path1))

print("\n--- A* Algorithm ---")
print(f"Distance: {distance2 / 1000:.2f} km")
print(f"Execution time: {time2:.4f} ms")
print("Path nodes:", len(path2))

road_map = folium.Map(
    location=source_location,
    zoom_start=14,
    tiles="OpenStreetMap"
)

folium.Marker(
    coordinates[source],
    popup="Source",
    icon=folium.Icon(color="green")
).add_to(road_map)

folium.Marker(
    coordinates[destination],
    popup="Destination",
    icon=folium.Icon(color="red")
).add_to(road_map)

for u, v in zip(path1, path1[1:]):
    edge = min(
        graph[u][v].values(),
        key=lambda data: data["length"]
    )

    if "geometry" in edge:
        points = [
            (y, x)
            for x, y in edge["geometry"].coords
        ]
    else:
        points = [coordinates[u], coordinates[v]]

    folium.PolyLine(
        points,
        color="blue",
        weight=5,
        opacity=0.9
    ).add_to(road_map)

road_map.fit_bounds(
    [coordinates[node] for node in path1]
)

output_file = DATA_DIR / "shortest_route.html"

road_map.save(str(output_file))

print("\nRoute map generated successfully!")