# Smart Route Optimizer Interview Guide

## One-minute introduction

Smart Route Optimizer is a full-stack application that calculates routes over real OpenStreetMap road data. React and Leaflet provide the map interface, while FastAPI loads a cached OSMnx graph and invokes custom Dijkstra and A* implementations. The project validates coordinates, handles directed road edges, reports execution and visited-node statistics, supports simulated traffic weights, and compares both algorithms.

## Why Dijkstra and A*

Dijkstra guarantees shortest distance using non-negative weighted edges and explores roads by current shortest distance. A* uses the same shortest-path principle plus a geographically informed heuristic, reducing explored nodes when the heuristic is admissible.

## Complexity

Dijkstra and A* use binary heaps and have O((V+E) log V) time complexity. A* can explore fewer nodes in practice. Space complexity is O(V) for distances, predecessors and the priority queue.

## Implemented project results

- The real Kukatpally network contains 8,933 nodes and 23,172 edges.
- Kukatpally-to-Moosapet routing returned 3.967 km with 60 path nodes in browser verification.
- Dijkstra and A* returned the same distance in a live comparison.
- Repeated benchmark results are stored in `docs/benchmarks/benchmark-results.csv`.
- Traffic values are clearly simulated; no live traffic provider is used.
- Road closures are request-scoped and recalculated by removing blocked directed node pairs.
