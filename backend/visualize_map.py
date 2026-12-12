
import folium
import osmnx as ox

from map_loader import load_graph, DATA_DIR

graph = load_graph()

road_map = folium.Map(
    location=[17.4948, 78.3996],
    zoom_start=14,
    tiles="OpenStreetMap"
)

edges = ox.graph_to_gdfs(graph, nodes=False)

folium.GeoJson(
    edges[["geometry"]].to_json(),
    name="Road Network",
    style_function=lambda feature: {
        "color": "blue",
        "weight": 2,
        "opacity": 0.6
    }
).add_to(road_map)

folium.Marker(
    [17.4948, 78.3996],
    popup="Kukatpally",
    tooltip="Kukatpally"
).add_to(road_map)

folium.LayerControl().add_to(road_map)

output_file = DATA_DIR / "road_network.html"

road_map.save(str(output_file))

print("Map created successfully!")
print("Map saved at:", output_file)
