from enum import Enum
from pydantic import ValidationError
from .parser import ParsingError
from .basemodels import (
    HubValidator,
    ConnectionValidator,
    NbDronesValidator
    )
from typing import Any


class MetadataType(str, Enum):
    ZONE = "zone"
    COLOR = "color"
    MAX_DRONES = "max_drones"
    MAX_LINK_CAPACITY = "max_link_capacity"


class DataType(str, Enum):
    """Type of data that is given in the map.txt"""
    NB_DRONES = "nb_drones"
    START_HUB = "start_hub"
    END_HUB = "end_hub"
    HUB = "hub"
    CONNECTION = "connection"


def validate_nb_drones(line: list[str]) -> int:
    """Check if nb_drones data is correct"""
    try:
        value: Any = line[1]
        drones: NbDronesValidator = NbDronesValidator(nb_drones=value)
        return drones.nb_drones
    except ValidationError as e:
        error_msg = e.errors()[0]["msg"]
        raise ParsingError(f"Invalid nb_drones value: {error_msg}")


def parse_metadata(list_metadata: list[str]) -> dict[str, str]:
    """Parse metadata in brackets"""
    metadata: dict[str, str] = {}
    for data in list_metadata:
        separate_data: list[str] = data.split('=')
        if len(separate_data) != 2:
            raise ParsingError("Invalid metadata format")
        key: str
        if separate_data[0].startswith('['):
            key = separate_data[0][1:]
        else:
            key = separate_data[0]
        if key in [item.value for item in MetadataType]:
            if separate_data[1].endswith(']'):
                value = separate_data[1][:-1]
            else:
                value = separate_data[1]
        else:
            raise ParsingError(
                f"'{separate_data[0]}' is not a valid type of data"
                )
        metadata[key] = value
    return metadata


def validate_hub(line: list[str]) -> dict[str, Any]:
    """check hub information and return dict with validated data"""
    temp_dict: dict[str, Any] = {}
    temp_dict['hub_type'] = line[0]
    hub_data: list[str] = line[1].split()
    if len(hub_data) < 3:
        raise ParsingError("Insufficient data to create a hub")
    temp_dict['hub_id'] = hub_data[0]
    temp_dict['coor_x'] = hub_data[1]
    temp_dict['coor_y'] = hub_data[2]
    temp_dict['zone_type'] = 'normal'
    temp_dict['zone_color'] = None
    temp_dict['max_drones'] = 1
    if len(hub_data) > 3:
        hub_len = len(hub_data)
        if hub_data[3].startswith('[') and hub_data[hub_len - 1].endswith(']'):
            hub_metadata: dict[str, str] = parse_metadata(hub_data[3:])
        else:
            raise ParsingError("Invalid metadata format "
                               "- Check metadata is correctly enclosed "
                               "in brackets [...]")
        if 'max_link_capacity' in hub_metadata:
            raise ParsingError("max_link_capacity is not a valid hub metadata")
        temp_dict['zone_type'] = hub_metadata.get('zone', 'normal')
        temp_dict['zone_color'] = hub_metadata.get('color', None)
        temp_dict['max_drones'] = hub_metadata.get('max_drones', '1')
    try:
        hub: HubValidator = HubValidator(**temp_dict)
        hub_dict: dict[str, Any] = {
            'hub_id': hub.hub_id,
            'coor_x': hub.coor_x,
            'coor_y': hub.coor_y,
            'zone_type': hub.zone_type,
            'zone_color': hub.zone_color,
            'max_drones': hub.max_drones
        }
        return hub_dict
    except ValidationError as e:
        error_msg = e.errors()[0]["msg"]
        raise ParsingError(
            f"An error ocurred while parsing a hub: {error_msg}"
            )


def validate_connection(line: list[str]) -> dict[str, Any]:
    """check hub information and return dict with validated data"""
    temp_dict: dict[str, Any] = {}
    temp_dict['max_link_capacity'] = 1
    connection_data: list[str] = line[1].split()
    if len(connection_data) in (1, 2):
        if connection_data[0].count('-') == 1:
            temp_dict['connection_name'] = connection_data[0]
            connection_zones: list[str] = connection_data[0].split('-')
            if len(connection_zones) == 2:
                temp_dict['connection_zones'] = connection_zones
        else:
            raise ParsingError(f"Connection name '{connection_data[0]} "
                               "does not match the correct format "
                               "'zoneA-zoneB")
        if len(connection_data) == 2:
            if (
                connection_data[1].startswith('[')
                and connection_data[1].endswith(']')
            ):
                metadata_list: list[str] = connection_data[1].split()
                connection_metadata: dict[str, str] = (
                    parse_metadata(metadata_list)
                 )
                for key in connection_metadata:
                    if key != MetadataType.MAX_LINK_CAPACITY:
                        raise ParsingError(f"Metadata '{key}' is not valid "
                                           "for connections")
                    else:
                        temp_dict['max_link_capacity'] = (
                            connection_metadata['max_link_capacity']
                        )
            else:
                raise ParsingError("Invalid metadata format "
                                   "- Check metadata is correctly enclosed "
                                   "in brackets [...]")
    else:
        raise ParsingError("Connection does not match the correct format "
                           "'connection: zoneA-ZoneB [metadata=x]'")
    try:
        connection: ConnectionValidator = ConnectionValidator(**temp_dict)
        connection_dict: dict[str, Any] = {
            'connection_name': connection.connection_name,
            'connection_zones': connection.connection_zones,
            'max_link_capacity': connection.max_link_capacity
        }
        return connection_dict
    except ValidationError as e:
        error_msg = e.errors()[0]["msg"]
        raise ParsingError(
            f"An error ocurred while parsing a connection: {error_msg}"
            )


def validate_data(line: list[str], simulation_data: dict[str, Any]) -> None:
    """validate data according to type"""
    key: str
    if line[0] == DataType.NB_DRONES:
        value: int = validate_nb_drones(line)
        key = line[0]
        simulation_data[key] = value
    elif line[0] == DataType.START_HUB:
        key = line[0]
        start_hub: dict[str, Any] = validate_hub(line)
        if 'start_hub' not in simulation_data:
            simulation_data[key] = start_hub
        else:
            raise ParsingError(
                "Invalid input: More than one start zone provided."
                )
    elif line[0] == DataType.END_HUB:
        key = line[0]
        end_hub: dict[str, Any] = validate_hub(line)
        if 'end_hub' not in simulation_data:
            simulation_data[key] = end_hub
        else:
            raise ParsingError(
                "Invalid input: More than one end zone provided."
                )
    elif line[0] == DataType.HUB:
        hub: dict[str, Any] = validate_hub(line)
        simulation_data['zones'].append(hub)
    elif line[0] == DataType.CONNECTION:
        connection: dict[str, Any] = (
            validate_connection(line)
            )
        simulation_data['connections'].append(connection)
