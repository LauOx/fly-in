from graph import Graph, Zone, ZoneType, Connection
from typing import Any


class ParsingError(Exception):
    """Custom exception for parsing errors."""
    pass


def build_zones(
        start: dict[str, Any],
        end: dict[str, Any],
        zone_list: list[dict[str, Any]]) -> dict[str, Zone]:
    """Builds a dictionary of zones from parsed data
    Args:
        start (dict): Dictionary containing start hub data.
        end (dict): Dictionary containing end hub data.
        zone_list (list): List of dictionaries containing zone data.
    Returns:
        dict[str, Zone]: A dictionary mapping zone names to Zone objects.
    """
    graph_zones: dict[str, Zone] = {}
    start_hub: Zone = Zone(
        start['hub_id'],
        start['coor_x'],
        start['coor_y'],
        ZoneType(start['zone_type']),
        start['zone_color'],
        start['max_drones'])
    end_hub: Zone = Zone(
        end['hub_id'],
        end['coor_x'],
        end['coor_y'],
        ZoneType(end['zone_type']),
        end['zone_color'],
        end['max_drones'])
    graph_zones[start['hub_id']] = start_hub
    graph_zones[end['hub_id']] = end_hub
    for zone in zone_list:
        new_hub: Zone = Zone(
            zone['hub_id'],
            zone['coor_x'],
            zone['coor_y'],
            ZoneType(zone['zone_type']),
            zone['zone_color'],
            zone['max_drones'])
        graph_zones[zone['hub_id']] = new_hub
    return graph_zones


def build_connections(
        connection_list: list[dict[str, Any]]
        ) -> list[Connection]:
    """Builds a list of connections from parsed data
    Args:
        connection_list (list): List of dictionaries
        containing connection data.
    Returns:
        list[Connection]: A list of Connection objects.
    """
    graph_connections: list[Connection] = []
    for connection in connection_list:
        nodes_list: list[str] = connection['connection_zones']
        zoneA: str = nodes_list[0]
        zoneB: str = nodes_list[1]
        nodes: tuple[str, str] = zoneA, zoneB
        max_link_capacity: int | None = connection['max_link_capacity']
        new_connection: Connection = Connection(nodes, max_link_capacity)
        graph_connections.append(new_connection)
    return graph_connections


def build_graph(simulation_data: dict[str, Any]) -> 'Graph':
    """Builds a Graph object from parsed simulation data
    Args:
        simulation_data (dict): Dictionary containing parsed simulation data.
    Returns:
        Graph: A Graph object representing the zones and connections.
    """
    start_zone: str = simulation_data['start_hub']['hub_id']
    end_zone: str = simulation_data['end_hub']['hub_id']
    zones: dict[str, Zone] = build_zones(
        simulation_data['start_hub'],
        simulation_data['end_hub'],
        simulation_data['zones']
    )
    connections: list[Connection] = (
        build_connections(simulation_data['connections'])
    )
    nb_drones: int = simulation_data['nb_drones']
    the_graph: Graph = Graph(
        start_zone, end_zone, zones, connections, nb_drones
        )

    return the_graph


def parse_map(file_path: str) -> dict[str, Any]:
    """Parse the map file and return a dictionary of simulation data
    Args:
        file_path (str): Path to the map file.
    Returns:
        dict[str, list[str]]: A dictionary containing parsed simulation data.
    Raises:
        ParsingError: If there is an error reading or parsing the map file.
    """
    try:
        with open(file_path, mode="r", encoding="utf-8") as file:
            content = file.readlines()
    except FileNotFoundError as e:
        raise ParsingError("Map file not found: "
                           f"{file_path}: {e}")
    except PermissionError as e:
        raise ParsingError("Permission error trying to open: "
                           f"{file_path}: {e}")

    except IsADirectoryError as e:
        raise ParsingError(f"{file_path} is a directory: {e}")

    except OSError as e:
        raise ParsingError("OS error opening config file "
                           f"'{file_path}': {e}")
    simulation_data: dict[str, Any] = {}
    simulation_zones: list[dict[str, Any]] = []
    simulation_connections: list[dict[str, Any]] = []
    simulation_data['zones'] = simulation_zones
    simulation_data['connections'] = simulation_connections
    for line in content:
        c_index = line.find('#')
        if c_index != -1:
            line = line[:c_index]
        data_in_line: list[str] = line.split(':')
        from .validate_format import validate_data, DataType
        if data_in_line[0] in [item.value for item in DataType]:
            validate_data(data_in_line, simulation_data)
        else:
            if data_in_line[0] == '\n' or not data_in_line[0]:
                continue
            else:
                raise ParsingError(
                    f"{data_in_line[0]} is not a valid data type"
                    )
    from .validate_simulation import validate_simulation
    validate_simulation(simulation_data)

    return simulation_data
