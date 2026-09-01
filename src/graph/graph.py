from .zone import Zone
from .connection import Connection


class GraphError(Exception):
    """Custom exception for Graph errors."""
    pass


class Graph:
    """Represent a graph of zones and connections."""
    def __init__(self,
                 start_zone: str,
                 end_zone: str,
                 zones: dict[str, Zone],
                 connections: list[Connection],
                 nb_drones: int
                 ) -> None:
        self.start_zone: str = start_zone
        self.end_zone: str = end_zone
        self.zones: dict[str, Zone] = zones
        self.connections: list[Connection] = connections
        self.nb_drones: int = nb_drones
        self.adjacency: dict[str, list[str]] = self.get_adjacency()

    def get_adjacency(self) -> dict[str, list[str]]:
        """Create a dict with the zone and its neighbours"""
        adjacency: dict[str, list[str]] = {}
        for name in self.zones.keys():
            key: str = name
            link_list: list[str] = []
            for link in self.connections:
                if key in link.nodes:
                    new_item: str = (
                        link.nodes[0] if link.nodes[0] != key
                        else link.nodes[1]
                        )
                    link_list.append(new_item)
            adjacency[key] = link_list
        return adjacency

    def get_connection_name(self, zoneA: str, zoneB: str) -> str:
        """
        Given two zone names, find the connection
        and return the connection name
        """
        for connection in self.connections:
            if zoneA in connection.nodes and zoneB in connection.nodes:
                return connection.get_name()
        else:
            raise GraphError(
                f"Connection between '{zoneA}' and '{zoneB}' not found"
                )
