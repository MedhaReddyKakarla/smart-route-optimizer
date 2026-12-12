import time

from graph import create_sample_graph, COORDINATES
from algorithms.dijkstra import dijkstra
from algorithms.astar import astar


def main():
    g = create_sample_graph()

    source = input("Enter source: ").strip().upper()
    destination = input("Enter destination: ").strip().upper()

    start = time.perf_counter()
    path1, distance1 = dijkstra(g.graph, source, destination)
    time1 = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    path2, distance2 = astar(
        g.graph, source, destination, COORDINATES
    )
    time2 = (time.perf_counter() - start) * 1000

    print("\n--- Dijkstra Algorithm ---")

    if path1:
        print("Path:", " -> ".join(path1))
        print("Distance:", distance1, "km")
        print(f"Execution time: {time1:.4f} ms")
    else:
        print("No route found")

    print("\n--- A* Algorithm ---")

    if path2:
        print("Path:", " -> ".join(path2))
        print("Distance:", distance2, "km")
        print(f"Execution time: {time2:.4f} ms")
    else:
        print("No route found")


if __name__ == "__main__":
    main()