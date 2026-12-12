
class Graph:
    def __init__(self):
        self.graph = {}

    def add_node(self, node):
        if node not in self.graph:
            self.graph[node] = []

    def add_edge(self, source, destination, weight):
        self.add_node(source)
        self.add_node(destination)

        self.graph[source].append((destination, weight))
        self.graph[destination].append((source, weight))

    def display(self):
        for node, neighbours in self.graph.items():
            print(node, "->", neighbours)


def create_sample_graph():
    g = Graph()

    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 2)
    g.add_edge("B", "C", 1)
    g.add_edge("B", "D", 5)
    g.add_edge("C", "D", 8)
    g.add_edge("B", "E", 3)
    g.add_edge("D", "E", 2)

    return g


if __name__ == "__main__":
    g = create_sample_graph()
    g.display()
COORDINATES = {
    "A": (0, 0),
    "B": (3, 0),
    "C": (2, 0),
    "D": (6, 0),
    "E": (5, 1)
}