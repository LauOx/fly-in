import math
from graph import Graph, Zone, ZoneType
import heapq

def find_path(the_graph: "Graph", start: str, end: str) -> list[str]:
    """Pathfinder"""
    distances: dict[str, int | float] = {
        name:(0 if name == start else math.inf)
        for name in the_graph.zones.keys()
        }
    predecessor: dict[str, str | None] = {
        name:None for name in the_graph.zones.keys()
    }
    visited: set[str] = set()
    queue: list[tuple[int | float, str]] = [(0, start)]

    while queue:
        (current_distance, current_zone) = heapq.heappop(queue)

        if current_zone in visited:
            continue # continue rompe esta ejecución y vuelve a empezar desde while

        visited.add(current_zone)

        if current_zone == end:
            break

        for adjacent in the_graph.adjacency[current_zone]:
            adj_zone = the_graph.zones[adjacent]
            if adj_zone.zone_type == ZoneType.BLOCKED:
                continue
            candidate_distance = current_distance + adj_zone.cost
            if candidate_distance < distances[adjacent]:
                distances[adjacent] = candidate_distance
                predecessor[adjacent] = current_zone
                new_tuple: tuple[int | float, str] = candidate_distance, adjacent
                heapq.heappush(queue, new_tuple)

    path: list[str] = []
    current: str | None = end
    while current is not None:
        path.append(current)
        current = predecessor[current]

    path.reverse()

    return path