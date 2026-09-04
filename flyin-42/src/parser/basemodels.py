from pydantic import BaseModel, Field, model_validator
import math
from graph import ZoneType


class HubValidator(BaseModel):
    """Check and validate data for hubs given by map.txt"""
    hub_type: str = Field(..., min_length=1)
    hub_id: str = Field(..., min_length=1)
    coor_x: int = Field(...)
    coor_y: int = Field(...)
    zone_type: str | None = Field(default=None, min_length=1)
    zone_color: str | None = Field(default=None, min_length=1)
    max_drones: int | float | None = Field(default=None, ge=1)

    @model_validator(mode='after')
    def validate_zone_id(self) -> 'HubValidator':
        """Validate that the hub_id does not contain dashes."""
        if '-' in self.hub_id:
            raise ValueError(
                                  "The connection syntax forbids dashes in "
                                  "zone names"
                                  )
        return self

    @model_validator(mode='after')
    def validate_zone_type(self) -> 'HubValidator':
        """Validate that the zone_type is valid if provided."""
        if (
            self.zone_type
            and self.zone_type not in [item.value for item in ZoneType]
        ):
            raise ValueError(
                f"Zone type '{self.zone_type}' in '{self.hub_id}' is not valid"
            )
        return self

    @model_validator(mode='after')
    def max_drones_limit(self) -> 'HubValidator':
        """Set max_drones to infinite for start and end hubs."""
        from .validate_format import DataType
        if (
            self.hub_type == DataType.START_HUB
            or self.hub_type == DataType.END_HUB
        ):
            self.max_drones = math.inf
        return self


class ConnectionValidator(BaseModel):
    """Check and validate data for connections given by map.txt"""
    connection_name: str = Field(..., min_length=1)
    connection_zones: list[str] = Field(..., min_length=2, max_length=2)
    max_link_capacity: int | None = Field(default=None, ge=1)


class NbDronesValidator(BaseModel):
    """Check and validate data for hubs given by map.txt"""
    nb_drones: int = Field(..., ge=1)
