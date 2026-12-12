import math

from algorithms.dijkstra import dijkstra
from algorithms.astar import astar, geo_heuristic
import networkx as nx


def directed_graph():
    return {
        "A": [("B", 2), ("C", 10)],
        "B": [("C", 1), ("D", 20)],
        "C": [("D", 3)],
        "D": [],
        "X": [],
    }


def coordinates():
    return {
        "A": (17.49, 78.39),
        "B": (17.491, 78.391),
        "C": (17.492, 78.392),
        "D": (17.493, 78.393),
        "X": (17.5, 78.4),
    }


def test_dijkstra_and_astar_match_shortest_distance():
    graph = directed_graph()
    coords = coordinates()
    dijkstra_path, dijkstra_distance, _ = dijkstra(graph, "A", "D", True)
    astar_path, astar_distance, _ = astar(graph, "A", "D", coords, lambda *_args: 0, True)
    assert dijkstra_distance == astar_distance == 6
    assert dijkstra_path == astar_path


def test_disconnected_graph():
    assert dijkstra(directed_graph(), "A", "X", True)[0] == []
    assert astar(directed_graph(), "A", "X", coordinates(), geo_heuristic, True)[0] == []


def test_identical_nodes():
    assert dijkstra(directed_graph(), "A", "A", True)[0] == ["A"]
    assert astar(directed_graph(), "A", "A", coordinates(), geo_heuristic, True)[0] == ["A"]


def test_invalid_nodes():
    assert dijkstra(directed_graph(), "missing", "D", True)[1] == math.inf
    assert astar(directed_graph(), "missing", "D", coordinates(), geo_heuristic, True)[1] == math.inf


def test_one_way_and_parallel_edges():
    graph = {"A": [("B", 9), ("B", 4)], "B": [], "C": [("A", 1)]}
    path, distance, _ = dijkstra(graph, "A", "B", True)
    assert path == ["A", "B"]
    assert distance == 4
    assert dijkstra(graph, "B", "A", True)[0] == []


def test_networkx_reference():
    graph = nx.DiGraph()
    graph.add_edge("A", "B", weight=2)
    graph.add_edge("B", "D", weight=20)
    graph.add_edge("A", "C", weight=10)
    graph.add_edge("C", "D", weight=3)
    adjacency = {node: [(v, data["weight"]) for v, data in graph[node].items()] for node in graph}
    _, distance, _ = dijkstra(adjacency, "A", "D", True)
    assert distance == nx.shortest_path_length(graph, "A", "D", weight="weight")


def test_distance_and_time_weight_refer_to_separate_units():
    graph = {"A": [("B", 1000.0)], "B": []}
    path, distance, _ = dijkstra(graph, "A", "B", True)
    assert path == ["A", "B"]
    assert distance == 1000.0


def test_networkx_grid_route_matches_both_algorithms():
    graph = nx.DiGraph()
    graph.add_edge("A", "B", weight=3)
    graph.add_edge("A", "C", weight=1)
    graph.add_edge("C", "B", weight=1)
    adjacency = {
        node: [(target, data["weight"]) for target, data in graph[node].items()]
        for node in graph
    }
    coordinates = {"A": (0, 0), "B": (2, 0), "C": (1, 0)}
    dijkstra_result = dijkstra(adjacency, "A", "B", True)
    astar_result = astar(adjacency, "A", "B", coordinates, lambda *_: 0, True)
    reference = nx.shortest_path_length(graph, "A", "B", weight="weight")
    assert dijkstra_result[1] == astar_result[1] == reference
