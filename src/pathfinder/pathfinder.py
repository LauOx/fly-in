import math
from graph import Graph, ZoneType
import heapq
from typing import Any


class PathError(Exception):
    """Custom exception for pathfinding errors."""
    pass


def find_path(the_graph: "Graph", start: str, end: str) -> list[str]:
    """
    Find the shortest path from start to end in the graph
    using Dijkstra's algorithm.
    Args:
        the_graph (Graph): The graph containing zones and connections.
        start (str): The starting zone name.
        end (str): The ending zone name.
    Returns:
        list[str]: A list of zone names representing the shortest path
        from start to end.
    Raises:
        PathError: If the start and end zones are not connected.
    """
    distances: dict[str, int | float] = {
        name: (0 if name == start else math.inf)
        for name in the_graph.zones.keys()
        }
    predecessor: dict[str, str | None] = {
        name: None for name in the_graph.zones.keys()
    }
    priority_count: dict[str, int] = {
        name: 0 for name in the_graph.zones.keys()
    }
    visited: set[str] = set()
    queue: list[tuple[int | float, str]] = [(0, start)]

    while queue:
        (current_distance, current_zone) = heapq.heappop(queue)

        if current_zone in visited:
            continue

        visited.add(current_zone)

        if current_zone == end:
            break

        for adjacent in the_graph.adjacency[current_zone]:
            adj_zone = the_graph.zones[adjacent]
            if adj_zone.zone_type == ZoneType.BLOCKED:
                continue
            adj_zone_cost: Any = (
                0 if adj_zone.cost is None else adj_zone.cost
            )
            candidate_distance = current_distance + adj_zone_cost
            priority_to_adjacent = priority_count[current_zone] + (
                1 if adj_zone.zone_type == ZoneType.PRIORITY else 0
            )
            if candidate_distance < distances[adjacent]:
                distances[adjacent] = candidate_distance
                priority_count[adjacent] = priority_to_adjacent
                predecessor[adjacent] = current_zone
                new_tuple: tuple[int | float, str] = (
                    candidate_distance, adjacent
                )
                heapq.heappush(queue, new_tuple)
            else:
                if (
                    candidate_distance == distances[adjacent]
                    and priority_to_adjacent > priority_count[adjacent]
                ):
                    priority_count[adjacent] = priority_to_adjacent
                    predecessor[adjacent] = current_zone
    path: list[str] = []
    current: str | None = end
    while current is not None:
        path.append(current)
        current = predecessor[current]
    if start not in path:
        raise PathError(
            f"start_hub '{start}' and end_hub '{end}' are not connected"
            )
    path.reverse()
    return path
