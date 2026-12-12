import csv
import random
import statistics
import time
from pathlib import Path

import networkx as nx

from algorithms.dijkstra import dijkstra
from algorithms.astar import astar
from map_loader import load_graph


def grid_graph(side):
    graph = nx.DiGraph()
    coords = {}
    for y in range(side):
        for x in range(side):
            node = y * side + x
            coords[node] = (y, x)
            if x + 1 < side:
                graph.add_edge(node, node + 1, weight=1.0)
            if y + 1 < side:
                graph.add_edge(node, node + side, weight=1.0)
            if x > 0:
                graph.add_edge(node, node - 1, weight=1.0)
            if y > 0:
                graph.add_edge(node, node - side, weight=1.0)
    adjacency = {
        node: [(target, data["weight"]) for target, data in graph[node].items()]
        for node in graph
    }
    return graph, adjacency, coords


def zero_heuristic(node, destination, coordinates):
    return 0.0


def benchmark(name, graph, adjacency, coordinates, source, destination, repeats=7):
    dijkstra_times = []
    astar_times = []
    dijkstra_result = None
    astar_result = None

    for _ in range(repeats):
        start = time.perf_counter()
        dijkstra_result = dijkstra(adjacency, source, destination, True)
        dijkstra_times.append((time.perf_counter() - start) * 1000)

        start = time.perf_counter()
        astar_result = astar(
            adjacency, source, destination, coordinates,
            zero_heuristic, True,
        )
        astar_times.append((time.perf_counter() - start) * 1000)

    weight_key = "length" if name == "Kukatpally road network" else "weight"
    nx_distance = nx.shortest_path_length(
        graph, source, destination, weight=weight_key
    )
    correct = (
        dijkstra_result[1] == nx_distance
        and astar_result[1] == nx_distance
    )
    return {
        "graph": name,
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "dijkstra_median_ms": round(statistics.median(dijkstra_times), 4),
        "astar_median_ms": round(statistics.median(astar_times), 4),
        "distance": nx_distance,
        "correct": correct,
        "dijkstra_visited": dijkstra_result[2],
        "astar_visited": astar_result[2],
    }


def write_svg(rows, path):
    width = 900
    height = 360
    left = 180
    right = 40
    top = 40
    bottom = 55
    chart_width = width - left - right
    chart_height = height - top - bottom
    max_time = max(
        max(row["dijkstra_median_ms"], row["astar_median_ms"])
        for row in rows
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">',
        '<rect width="100%" height="100%" fill="#111827"/>',
        '<text x="180" y="24" fill="#f8fafc" font-family="Arial" font-size="18">Median execution time (ms)</text>',
    ]
    row_height = chart_height / len(rows)
    for index, row in enumerate(rows):
        y = top + index * row_height
        parts.append(
            f'<text x="10" y="{y + 24}" fill="#cbd5e1" font-family="Arial" font-size="12">{row["graph"]}</text>'
        )
        dijkstra_width = chart_width * row["dijkstra_median_ms"] / max_time
        astar_width = chart_width * row["astar_median_ms"] / max_time
        parts.append(
            f'<rect x="{left}" y="{y + 8}" width="{dijkstra_width}" height="10" fill="#2563eb"/>'
        )
        parts.append(
            f'<rect x="{left}" y="{y + 24}" width="{astar_width}" height="10" fill="#a855f7"/>'
        )
        parts.append(
            f'<text x="{left + dijkstra_width + 5}" y="{y + 17}" fill="#93c5fd" font-family="Arial" font-size="10">{row["dijkstra_median_ms"]}</text>'
        )
        parts.append(
            f'<text x="{left + astar_width + 5}" y="{y + 33}" fill="#d8b4fe" font-family="Arial" font-size="10">{row["astar_median_ms"]}</text>'
        )
    parts.append(
        '<text x="180" y="338" fill="#93c5fd" font-family="Arial" font-size="11">Blue: Dijkstra  Purple: A*</text>'
    )
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def main():
    random.seed(42)
    rows = []
    for name, side in [
        ("100 nodes", 10),
        ("approx. 500 nodes", 22),
        ("approx. 1000 nodes", 32),
        ("approx. 5000 nodes", 71),
    ]:
        graph, adjacency, coordinates = grid_graph(side)
        source = 0
        destination = graph.number_of_nodes() - 1
        rows.append(benchmark(name, graph, adjacency, coordinates, source, destination))

    real_graph = load_graph()
    real_adjacency = {
        node: []
        for node in real_graph.nodes
    }
    for source, destination, data in real_graph.edges(data=True):
        real_adjacency[source].append((destination, float(data.get("length", 0.0))))
    real_coordinates = {
        node: (data["y"], data["x"])
        for node, data in real_graph.nodes(data=True)
    }
    real_nodes = list(real_graph.nodes)
    real_source = min(real_nodes, key=lambda node: abs(real_coordinates[node][0] - 17.4948) + abs(real_coordinates[node][1] - 78.3996))
    real_destination = min(real_nodes, key=lambda node: abs(real_coordinates[node][0] - 17.4840) + abs(real_coordinates[node][1] - 78.3900))
    rows.append(benchmark(
        "Kukatpally road network",
        real_graph,
        real_adjacency,
        real_coordinates,
        real_source,
        real_destination,
    ))

    output_dir = Path(__file__).resolve().parents[1] / "docs" / "benchmarks"
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "benchmark-results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    write_svg(rows, output_dir / "benchmark-chart.svg")
    print(csv_path)


if __name__ == "__main__":
    main()
