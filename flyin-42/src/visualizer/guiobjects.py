import math
import pygame
from typing import Any
from graph import Graph, Zone, ZoneType
from pathfinder import find_path
from .terminal import Palette
from enum import Enum

COLOR_BG = (30, 30, 46)
COLOR_EDGE = (100, 114, 125)
COLOR_NODE = (88, 91, 112)
COLOR_FRAME = (88, 91, 112)
COLOR_RESTRICTED = (243, 139, 168)
COLOR_DRONE = (166, 227, 161)
COLOR_TEXT = (205, 214, 244)


class TypeLetter(str, Enum):
    """Enumeration for type of zone"""
    normal = "N"
    blocked = "B"
    restricted = "R"
    priority = "P"


class Panel:
    """Represents a panel (container) in the GUI"""
    def __init__(
            self,
            width: int,
            height: int,
            pos_x: int,
            pos_y: int,
            title: str,
            content: Any) -> None:
        """Initialize the panel with size, position, title, and content"""
        self.width = width
        self.height = height
        self.size = width, height
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.pos = pos_x, pos_y
        self.title = title
        self.margin: int = 35
        self.padding: int = 5
        self.util_width: int = (width - (2 * self.padding))
        self.util_height: int = height - self.margin - self.padding
        self.util_size = self.util_width, self.util_height
        self.surface = pygame.Surface(self.size)
        self.content = content
        self.font = pygame.font.SysFont("Arial", 20)

    def render(self) -> None:
        """Clean and re-draw panel with its content"""
        margin_width: int = self.width - self.padding
        margin_height: int = self.height - self.padding
        pos_x: int = (self.width - margin_width) // 2
        pos_y: int = (self.height - margin_height) // 2
        margin_pos_and_size: tuple[int, int, int, int] = (
            pos_x, pos_y, margin_width, margin_height
        )
        self.surface.fill(COLOR_BG)
        pygame.draw.rect(
            self.surface,
            COLOR_FRAME,
            margin_pos_and_size,
            width=3,
            border_radius=15)
        panel_title = self.font.render(self.title, True, COLOR_TEXT)
        padding_text: int = self.padding + 3
        text_rect = panel_title.get_rect(
            midtop=(self.width // 2, padding_text + 8)
        )
        self.surface.blit(panel_title, text_rect)
        render_zone = self.surface.subsurface(
            self.padding, self.margin, self.util_width, self.util_height
        )
        self.content.draw(render_zone)


class Visualizer():
    """Base class for visualizers"""
    pass


class PathVisualizer(Visualizer):
    """Represents the path in the GUI, showing the zones in the path"""
    def __init__(self, the_graph: Graph) -> None:
        """Initialize the PathVisualizer with the graph"""
        self.graph = the_graph
        self.font = pygame.font.SysFont("Arial", 18)
        self.info_to_print: list[str] = []

    def render_wrapped_path(
            self,
            surface: pygame.Surface,
            path: list[str],
            font: pygame.font.Font,
            color: tuple[int, int, int],
            padding: int
            ) -> None:
        """Render the path with wrapping if it exceeds the surface width"""
        max_width: int = surface.get_width() - (padding * 2)
        lines: list[str] = []
        current_line: list[str] = []
        for zone in path:
            if not current_line:
                test_line = zone
            else:
                test_line = " → ".join(current_line + [zone])
            if self.font.size(test_line)[0] <= max_width:
                current_line.append(zone)
            else:
                lines.append(" → ".join(current_line) + " →")
                current_line = [zone]
        if current_line:
            lines.append(" → ".join(current_line))
        y = padding
        for line in lines:
            txt_surface = self.font.render(line, True, color)
            surface.blit(txt_surface, (padding, y))
            y += 25

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the path in the GUI"""
        start: str = self.graph.start_zone
        end: str = self.graph.end_zone
        path: list[str] = find_path(self.graph, start, end)
        padding = 30
        self.render_wrapped_path(surface, path, self.font, COLOR_TEXT, padding)

    def update(self, turn_line: str) -> None:
        pass


class DataVisualizer(Visualizer):
    """Represents the simulation data in the GUI"""
    def __init__(self, the_graph: Graph) -> None:
        """Initialize the DataVisualizer with the graph"""
        self.graph = the_graph
        self.font = pygame.font.SysFont("Arial", 18)
        self.info_to_print: list[str] = []

    def draw(self, surface: pygame.Surface) -> None:
        """Show simulation information in the 'Data Simulation' panel"""
        padding: int = 30
        y_pos = padding
        for info in self.info_to_print:
            txt: pygame.surface.Surface = self.font.render(
                info, True, COLOR_TEXT
                )
            surface.blit(txt, (padding, y_pos))
            y_pos += 20

    def update(self, turn_line: str) -> None:
        """Update active and delivered drones"""
        self.info_to_print.clear()
        self.info_to_print.append(f"Drones: {self.graph.nb_drones}")
        self.info_to_print.append(f"Total Zones: {len(self.graph.zones)}")
        restricted_zones: list[str] = [
            name for name, zone in self.graph.zones.items()
            if zone.zone_type == ZoneType.RESTRICTED
            ]
        self.info_to_print.append(f"Restricted Zones: {len(restricted_zones)}")
        end_zone: Zone = self.graph.zones[self.graph.end_zone]
        active_drones: int = self.graph.nb_drones - end_zone.occupation
        self.info_to_print.append(f"Active Drones: {active_drones}")
        self.info_to_print.append(f"Delivered Drones: {end_zone.occupation}")


class TurnVisualizer(Visualizer):
    """
    Represents the turn information (Drones moved in the turn) in the GUI
    """
    def __init__(self, the_graph: Graph) -> None:
        self.graph = the_graph
        self.font = pygame.font.SysFont("Arial", 18)
        self.info_to_print: list[str] = []
        self.turn_nb = 0

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the turn information in the GUI"""
        padding: int = 30
        y_pos = padding
        for info in self.info_to_print:
            txt: pygame.surface.Surface = self.font.render(
                info, True, COLOR_TEXT
                )
            surface.blit(txt, (padding, y_pos))
            y_pos += 20

    def update(self, turn_line: str) -> None:
        """Update the turn information"""
        self.info_to_print.clear()
        self.turn_nb += 1
        self.info_to_print.append(f"Turn counter: {str(self.turn_nb)}")
        moves: list[str] = turn_line.split()
        for move in moves:
            self.info_to_print.append(move)


class GraphVisualizer(Visualizer):
    """Represents the graph and drones in the GUI"""
    def __init__(self, the_graph: Graph):
        """Initialize the GraphVisualizer with the graph"""
        pygame.font.init()
        self.font = pygame.font.Font(None, 18)
        self.graph = the_graph
        self.node_adjacency: dict[str, list[str]] = self.graph.adjacency
        self.drones_on_screen: dict[str, list[str]] = {}
        self.show_zone_info: bool = (
            True if len(self.graph.zones) <= 15 else False
        )

    def _calculate_positions(
            self, width: int, height: int
            ) -> dict[str, tuple[int, int]]:
        """
        Distribute the nodes on the screen using basic circular format
        Returns a dictionary with the positions of
        each node(zone) in the graph.
        """
        positions: dict[str, tuple[int, int]] = {}
        zones = list(self.graph.zones.keys())
        total = len(zones)
        center_x, center_y = width // 2, height // 2
        radius = min(width, height) * 0.40
        for i, zone_name in enumerate(zones):
            angle = (2 * math.pi * i) / total if total > 0 else 0
            x = int(center_x + radius * math.cos(angle))
            y = int(center_y + radius * math.sin(angle))
            positions[zone_name] = (x, y)
        return positions

    def update(self, turn_line: str) -> None:
        """
        Process str of the current turn and saces each dron position (Node)
        """
        self.drones_on_screen.clear()
        if not turn_line.strip():
            return
        moves: list[str] = turn_line.strip().split()
        for move in moves:
            parts: list[str] = move.split("-")
            if len(parts) == 2:
                drone, zone = parts
                if zone not in self.drones_on_screen:
                    self.drones_on_screen[zone] = []
                    self.drones_on_screen[zone].append(drone)
            elif len(parts) == 3:
                drone, zone_org, zone_dst = parts
                connection_key = f"{zone_org}-{zone_dst}"
                if connection_key not in self.drones_on_screen:
                    self.drones_on_screen[connection_key] = []
                    self.drones_on_screen[connection_key].append(drone)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the graph and drones on the received surface"""
        width = surface.get_width()
        height = surface.get_height()
        node_positions: dict[str, tuple[int, int]] = (
            self._calculate_positions(width, height)
        )
        if not self.show_zone_info:
            omited_detalis: str = (
                "There are too many zones in the graph. "
                "The details will be omitted."
                )
            txt: pygame.surface.Surface = (
                self.font.render(omited_detalis, True, COLOR_TEXT)
            )
            surface.blit(txt, (30, height - 30))
        for zone_name in self.graph.zones.keys():
            start_pos = node_positions[zone_name]
            for adjacency in self.node_adjacency.get(zone_name, []):
                if adjacency in node_positions:
                    end_pos = node_positions[adjacency]
                    pygame.draw.line(
                        surface, COLOR_EDGE, start_pos, end_pos, 2
                        )

        for zone_name, position in node_positions.items():
            zone_obj: Zone = self.graph.zones[zone_name]
            color_str: str | None = zone_obj.color
            node_color: tuple[int, int, int] = (
                Palette.get_rgb(color_str) if color_str else COLOR_NODE
            )

            if zone_obj.name == self.graph.start_zone:
                drone_info: str = (
                    f"[D {zone_obj.occupation}/"
                    f"{self.graph.nb_drones}]"
                )
            elif zone_obj.name == self.graph.end_zone:
                drone_info = (
                    f"[D {zone_obj.occupation}/"
                    f"{self.graph.nb_drones}]"
                )
            else:
                drone_info = (
                    f"[D {zone_obj.occupation}/"
                    f"{zone_obj.capacity}]"
                )
            pygame.draw.circle(surface, node_color, position, 8)
            z_type: str = TypeLetter[zone_obj.zone_type].value
            render_text: list[str] = [
                f"[{zone_name.upper()}]-{z_type}",
                f"[C: {zone_obj.cost}]",
                drone_info,
            ]
            if self.show_zone_info:
                y_offset: int = 15
                for r_line in render_text:
                    txt = self.font.render(
                        r_line, True, COLOR_TEXT
                        )
                    surface.blit(
                        txt, (position[0] + 15, position[1] - y_offset)
                        )
                    y_offset -= 15
        for ubication, drones in self.drones_on_screen.items():
            if ubication in node_positions:
                pos_dron = node_positions[ubication]
            else:
                zones = ubication.split("-")
                if (len(zones) == 2 and zones[0] in node_positions
                        and zones[1] in node_positions):
                    org_x, org_y = node_positions[zones[0]]
                    dst_x, dst_y = node_positions[zones[1]]
                    pos_dron = (
                        int((org_x + dst_x) / 2), int((org_y + dst_y) / 2)
                        )
                else:
                    continue
            pygame.draw.circle(surface, COLOR_DRONE, pos_dron, 20, 2)
