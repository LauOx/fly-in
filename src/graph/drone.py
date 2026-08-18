class DroneError(Exception):
    """Custom exception for drone errors."""
    pass


class Drone:
    """Represent a drone moving through the graph of zones."""
    def __init__(
            self,
            name: str,
            current_location: str,
            goal: str,
            ) -> None:
        self.name: str = name
        self.current_location: str = current_location
        self.goal: str = goal
        self.next_zone: str | None = None
        self.path: list[str] | None = None
        self.turns_remining: int = 0
