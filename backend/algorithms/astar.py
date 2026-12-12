
import heapq
import math


def heuristic(node, destination, coordinates):
    x1, y1 = coordinates[node]
    x2, y2 = coordinates[destination]

    return math.hypot(x2 - x1, y2 - y1)


def geo_heuristic(node, destination, coordinates):
    lat1, lon1 = coordinates[node]
    lat2, lon2 = coordinates[destination]

    radius = 6371009

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    dlat = lat2 - lat1
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(
        math.sqrt(min(1, a))
    )


def astar(graph, source, destination, coordinates,
          heuristic_fn=heuristic, return_stats=False):

    if source not in graph or destination not in graph:
        result = ([], float("inf"))
        return (*result, 0) if return_stats else result

    distances = {node: float("inf") for node in graph}
    distances[source] = 0

    previous = {}
    visited = 0

    pq = [
        (heuristic_fn(source, destination, coordinates),
         0, source)
    ]

    while pq:
        priority, current_distance, current_node = heapq.heappop(pq)

        if current_distance > distances[current_node]:
            continue

        if current_node == destination:
            break
        visited += 1

        for neighbour, weight in graph[current_node]:
            new_distance = current_distance + weight

            if new_distance < distances[neighbour]:
                distances[neighbour] = new_distance
                previous[neighbour] = current_node

                f = new_distance + heuristic_fn(
                    neighbour, destination, coordinates
                )

                heapq.heappush(
                    pq, (f, new_distance, neighbour)
                )

    if distances[destination] == float("inf"):
        result = ([], float("inf"))
        return (*result, visited) if return_stats else result

    path = []
    current = destination

    while current != source:
        path.append(current)
        current = previous[current]

    path.append(source)
    path.reverse()

    result = (path, distances[destination])
    return (*result, visited) if return_stats else result
