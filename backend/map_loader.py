
import osmnx as ox
from pathlib import Path
import os

DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_DIR.mkdir(exist_ok=True)

GRAPH_FILE = Path(os.getenv("ROAD_NETWORK_FILE", DATA_DIR / "kukatpally.graphml")).resolve()
REGION = os.getenv("ROAD_NETWORK_REGION", "Kukatpally, Hyderabad, India")

ox.settings.use_cache = True
ox.settings.log_console = True


def load_graph():
    if GRAPH_FILE.exists():
        print("Loading saved road network...")
        graph = ox.load_graphml(GRAPH_FILE)

    else:
        print("Downloading road network...")

        if os.getenv("ROAD_NETWORK_MODE", "point").lower() == "place":
            graph = ox.graph_from_place(REGION, network_type="drive")
        else:
            graph = ox.graph_from_point(
                (17.4948, 78.3996),
                dist=int(os.getenv("ROAD_NETWORK_DISTANCE", "5000")),
                network_type="drive"
            )

        ox.save_graphml(graph, GRAPH_FILE)
        print("Road network saved successfully!")

    return graph


if __name__ == "__main__":
    graph = load_graph()

    print("\nRoad Network Details")
    print("Total nodes:", graph.number_of_nodes())
    print("Total edges:", graph.number_of_edges())
