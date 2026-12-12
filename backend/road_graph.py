from map_loader import load_graph


TRAFFIC_FACTORS = {
    "low": 1.0,
    "medium": 1.35,
    "heavy": 1.8,
}


def convert_graph(graph, traffic="medium", optimization="distance"):
    adjacency = {}

    for node in graph.nodes:
        adjacency[node] = []

    for source, destination, key, data in graph.edges(keys=True, data=True):
        length = float(data.get("length", 0.0))
        if length <= 0:
            continue

        if optimization == "time" or optimization == "traffic":
            speed_kph = 30.0
            maxspeed = data.get("maxspeed")
            if isinstance(maxspeed, list):
                maxspeed = maxspeed[0]
            if maxspeed:
                try:
                    speed_kph = float(str(maxspeed).split()[0])
                except (TypeError, ValueError):
                    pass
            speed_kph = max(speed_kph, 5.0)
            weight = (length / 1000.0) / speed_kph * 3600.0
            weight *= TRAFFIC_FACTORS.get(traffic, 1.35)
        else:
            weight = length

        existing = next(
            ((i, item) for i, item in enumerate(adjacency[source])
             if item[0] == destination),
            None
        )
        if existing:
            index, (_, old_weight) = existing
            if weight < old_weight:
                adjacency[source][index] = (destination, weight)
        else:
            adjacency[source].append((destination, weight))

    return adjacency


if __name__ == "__main__":
    graph = load_graph()
    adjacency = convert_graph(graph)

    print("Total nodes:", len(adjacency))
    print("Graph conversion successful!")