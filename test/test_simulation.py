from pathlib import Path
import math
from typing import Any
import pytest
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))


start_hub: dict[str, Any] = {
    'hub_id': 'start',
    'coor_x': 0, 'coor_y': 0,
    'zone_type': 'normal',
    'zone_color': 'green',
    'max_drones': math.inf
    }

waypoint1: dict[str, Any] = {
    'hub_id': 'waypoint1',
    'coor_x': 0, 'coor_y': 0,
    'zone_type': 'normal',
    'zone_color': 'blue',
    'max_drones': 1
    }

waypoint2: dict[str, Any] = {
    'hub_id': 'waypoint2',
    'coor_x': 2, 'coor_y': 0,
    'zone_type': 'normal',
    'zone_color': 'blue',
    'max_drones': 1
    }

end_hub: dict[str, Any] = {
    'hub_id': 'goal',
    'coor_x': 3, 'coor_y': 0,
    'zone_type': 'normal',
    'zone_color': 'red',
    'max_drones': math.inf
    }

zone_list: list[dict[str, Any]] = [
    start_hub,
    waypoint1,
    waypoint2,
    end_hub
    ]

connections: list[dict[str, Any]] = [
    {
        'connection_name': 'start-waypoint1',
        'connection_zones': ['start', 'waypoint1'],
        'max_link_capacity': 1
        },
    {
        'connection_name': 'waypoint1-waypoint2',
        'connection_zones': ['waypoint1', 'waypoint2'],
        'max_link_capacity': 1
        },

    {
        'connection_name': 'waypoint2-goal',
        'connection_zones': ['waypoint2', 'goal'],
        'max_link_capacity': 1}
        ]


def test_zone_creation() -> None:
    """Verify that a node is created with the correct atributes"""
    from src.graph.zone import Zone, ZoneType
    zone = Zone(
        "start_zone",
        10,
        20,
        ZoneType.NORMAL,
        'Yellow',
        5
    )
    assert zone.name == "start_zone"
    assert 10 in zone.coordinates
    assert 20 in zone.coordinates
    assert zone.capacity == 5


def test_connection_creation() -> None:
    """Verify that a connection atributes save the
    correct information."""
    from src.graph.connection import Connection
    nodes_tuple: tuple[str, str] = ('start_zone', 'end_zone')
    conn = Connection(
        nodes_tuple, 2
    )
    assert conn.max_link_capacity == 2
    assert "start_zone" in conn.nodes


def test_coor_values() -> None:
    """Verify that the coordinates of the zones are valid"""
    from src.parser.validate_simulation import (
        validate_zones_coor,
        SimulationValidationError
        )
    with pytest.raises(SimulationValidationError):
        validate_zones_coor(zone_list)


def test_coor_names() -> None:
    """Verify that the names of the connections are valid"""
    from src.parser.validate_simulation import (
        validate_zones_coor,
        validate_connection_names,
        SimulationValidationError
        )
    name_list: list[str] = [name for name in connections]
    with pytest.raises(SimulationValidationError):
        validate_connection_names(name_list)
        validate_zones_coor(zone_list)
