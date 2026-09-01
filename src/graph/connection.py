class ConnectionError(Exception):
    """Custom exception for connection errors."""
    pass


class Connection:
    """Represent the edges between the nodes (zones)"""
    def __init__(self,
                 nodes: tuple[str, str],
                 max_link_capacity: int | None) -> None:
        self.nodes: tuple[str, str] = nodes
        self.max_link_capacity: int = (
            1 if max_link_capacity is None else max_link_capacity
            )
        self.occupation: int = 0

    def get_name(self) -> str:
        """Return the name of the connection in the format 'node1-node2'."""
        return self.nodes[0] + '-' + self.nodes[1]
