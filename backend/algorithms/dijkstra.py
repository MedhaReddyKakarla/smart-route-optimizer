import heapq


def dijkstra(graph, source, destination, return_stats=False):
    if source not in graph or destination not in graph:
        result = ([], float("inf"))
        return (*result, 0) if return_stats else result

    distances = {node: float("inf") for node in graph}
    distances[source] = 0

    previous = {}
    pq = [(0, source)]
    visited = 0

    while pq:
        current_distance, current_node = heapq.heappop(pq)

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

                heapq.heappush(pq, (new_distance, neighbour))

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