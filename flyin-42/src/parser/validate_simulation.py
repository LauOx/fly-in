from typing import Any


class SimulationValidationError(Exception):
    """Custom exception for simulation validation errors."""
    pass


def validate_zones_coor(zones_list: list[dict[str, Any]]) -> None:
    """
    Validate that each zone has unique coordinates
    Args:
        zones_list (list[dict]): List of dictionaries containing zone data.
    Raises:
        SimulationValidationError: If any two zones have the same coordinates.
    """
    coor_list: list[tuple[Any, ...]] = []
    for zone in zones_list:
        x, y = zone['coor_x'], zone['coor_y']
        coor_tuple: tuple[Any, ...] = x, y
        coor_list.append(coor_tuple)
    if len(coor_list) != len(set(coor_list)):
        raise SimulationValidationError(
            "Each zone must have unique coordinates"
            )


def validate_connection_names(connection_names: list[str]) -> None:
    """
    Validate that connection names are unique,
    considering bidirectional matches
    Args:
        connection_names (list): List of connection names.
    Raises:
        SimulationValidationError: If any two connections have the same names
        (considering bidirectional matches).
    """
    name_list: list[tuple[Any, ...]] = []
    for name in connection_names:
        name_split: list[str] = name.split('-')
        zoneA, zoneB = name_split[0], name_split[1]
        name_tuple: tuple[Any, ...] = zoneA, zoneB
        name_list.append(name_tuple)
    name_list_sorted = [tuple(sorted(t)) for t in name_list]
    if len(name_list_sorted) != len(set(name_list_sorted)):
        raise SimulationValidationError(
            "Connection names must be unique "
            "(including bidirectional matches: zoneA-zoneB is "
            "equivalent to zoneB-zoneA)."
        )


def validate_simulation(simulation_data: dict[str, Any]) -> None:
    """Validate the simulation data for zones and connections
    Args:
        simulation_data (dict): Dictionary containing parsed simulation data.
    Raises:
        SimulationValidationError: If any validation checks fail.
    """
    if 'start_hub' not in simulation_data.keys():
        raise SimulationValidationError(
            "'start_hub' was not found in hubs given"
        )
    if 'end_hub' not in simulation_data.keys():
        raise SimulationValidationError(
            "'end_hub' was not found in hubs given"
        )
    if len(simulation_data.get('zones', [])) != 0:
        zones_names: list[str] = [
            zone['hub_id'] for zone in simulation_data['zones']
            ]
        zones_names.append(simulation_data['start_hub']['hub_id'])
        zones_names.append(simulation_data['end_hub']['hub_id'])
        if len(zones_names) != len(set(zones_names)):
            raise SimulationValidationError(
                "Each hub must have an unique hub_id"
            )
    else:
        raise SimulationValidationError(
            "Map does not contain any zones"
        )
    if simulation_data['start_hub'] and simulation_data['end_hub']:
        coor_check: list[dict[str, Any]] = simulation_data['zones']
        validate_zones_coor(coor_check)
    else:
        raise SimulationValidationError(
            "Unable to find start and end hub, check map format"
        )
    if len(simulation_data['connections']) > 0:
        connection_names: list[str] = [
            connection['connection_name']
            for connection in simulation_data['connections']
        ]
        validate_connection_names(connection_names)
    else:
        raise SimulationValidationError(
            "Map does not contain any connection"
        )
    connection_zones: list[str] = []
    for zone in connection_names:
        name: list[str] = zone.split('-')
        connection_zones.append(name[0])
        connection_zones.append(name[1])
    zone_connection_set: set[str] = set(
        zones_names).symmetric_difference(set(connection_zones)
                                          )
    if len(zone_connection_set) > 0:
        raise SimulationValidationError(
            f"No match found for this zone / connection: {zone_connection_set}"
            " All connection must represent the union of two existent zones"
        )
