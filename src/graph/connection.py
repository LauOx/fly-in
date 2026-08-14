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

    def get_name(self) -> str:
        """Get the name of the connection as 'A-B' for output"""
        return self.nodes[0] + '-' + self.nodes[1]
