import sys
from pathlib import Path

# Añades la raíz del proyecto (fly-in)
sys.path.append(str(Path(__file__).resolve().parent.parent))
# Añades también la carpeta src
sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

# Ahora funcionan ambas formas de importar
import math
from typing import Any
import pytest
from src.parser.validate_simulation import (
    validate_zones_coor,
    validate_connection_names,
    SimulationValidationError
)
from src.graph.zone import Zone, ZoneType
from src.graph.connection import Connection

start_hub: dict[str, Any] = {
    'hub_id': 'start',
    'coor_x': 0, 'coor_y': 0,
    'zone_type': 'normal',
    'zone_color': 'green',
    'max_drones': math.inf
    }

waypoint1: dict[str, Any] = {
    'hub_id': 'waypoint1',
    'coor_x': 0, 'coor_y': 0, # duplicated coordinate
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
    nodes_tuple: tuple[str, str] = ('start_zone', 'end_zone')
    conn = Connection(
        nodes_tuple,
        2
    )
    assert conn.max_link_capacity == 2
    assert "start_zone" in conn.nodes


def test_coor_values() -> None:
    with pytest.raises(SimulationValidationError):
        validate_zones_coor(zone_list)


def test_coor_names() -> None:
    name_list:list[str] = name for name in connections.
    with pytest.raises(SimulationValidationError):
        validate_connection_names(connection_names: list[str])
        validate_zones_coor(zone_list)