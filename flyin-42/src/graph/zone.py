from enum import Enum


class ZoneError(Exception):
    """Custom exception for zone errors."""
    pass


class ZoneType(str, Enum):
    """Enumeration for different types of zones."""
    NORMAL = "normal"
    BLOCKED = "blocked"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Zone:
    """Represent a zone in the graph."""
    def __init__(
            self,
            name: str,
            x: int, y: int,
            zone_type: ZoneType | None,
            color: str | None,
            capacity: int | None) -> None:
        self.name: str = name
        self.coordinates: tuple[int, int] = (x, y)
        self.zone_type: ZoneType = (
            ZoneType.NORMAL if zone_type is None else zone_type
        )
        self.color: str | None = color
        self.capacity: int = 1 if capacity is None else capacity
        self.is_accessible: bool = (
            False if self.zone_type == ZoneType.BLOCKED else True
            )
        self.cost: int | None = self.zoneCost()
        self.occupation: int = 0

    def zoneCost(self) -> int | None:
        """Get the node 'cost' depending on the self.type"""
        if self.zone_type in (ZoneType.NORMAL, ZoneType.PRIORITY):
            return 1
        elif self.zone_type == ZoneType.RESTRICTED:
            return 2
        else:
            return None
