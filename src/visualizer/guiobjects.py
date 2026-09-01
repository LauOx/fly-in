import sys
import math
import pygame
from typing import Any
from graph import Graph, Zone, ZoneType, Connection
from .terminal import Palette
from enum import Enum

COLOR_BG = (30, 30, 46)          # Fondo oscuro
COLOR_EDGE = (100, 114, 125)     # Conexiones / Aristas
COLOR_NODE = (88, 91, 112)       # Nodos normales
COLOR_FRAME = (88, 91, 112)       # Nodos normales
COLOR_RESTRICTED = (243, 139, 168) # Zonas restringidas
COLOR_DRONE = (166, 227, 161)    # Drones (Verde)
COLOR_TEXT = (205, 214, 244) # texto

class TypeLetter(str, Enum):
    """Enumeration for type of zone"""
    normal = "N"
    blocked = "B"
    restricted = "R"
    priority = "P"

class Panel:
    def __init__(self,
    width: int,
    height: int,
    pos_x: int,
    pos_y: int,
    title: str,
    content: Any) -> None: 
        """Initialize panel (container)"""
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
        """Clean and re-draw content"""
        margin_width: int = self.width - self.padding
        margin_height: int = self.height - self.padding
        pos_x: int = (self.width - margin_width) // 2
        pos_y: int = (self.height - margin_height) // 2
        margin_pos_and_size: tuple[int, ...] = (
            pos_x, pos_y, margin_width, margin_height
        )
        self.surface.fill(COLOR_BG)
        pygame.draw.rect(
            self.surface,
            COLOR_FRAME,
            margin_pos_and_size,
            width = 3,
            border_radius = 15)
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

# VISUALIZERS
class Visualizer():
    """"""
    pass

    def draw(self) -> None:
        """"""
        pass

    def update(self) -> None:
        """"""
        pass


class PathVisualizer(Visualizer):
    """"""
    pass

    def draw(self, surface: pygame.Surface) -> None:
        """"""
        pass

    def update(self, turn_line: str) -> None:
        """"""
        pass


class DataVisualizer(Visualizer):
    """"""
    pass

    def draw(self, surface: pygame.Surface) -> None:
        """"""
        pass

    def update(self, turn_line: str) -> None:
        """"""
        pass


class TurnVisualizer(Visualizer):
    """"""
    pass

    def draw(self, surface: pygame.Surface) -> None:
        """"""
        pass

    def update(self, turn_line: str) -> None:
        """"""
        pass


class GraphVisualizer(Visualizer):
    """Represents the graphical user interface"""
    def __init__(self, the_graph: Graph):
        pygame.font.init()
        self.font = pygame.font.Font(None, 18)
        self.graph = the_graph
        self.node_adjacency: dict[str, list[str]] = self.graph.adjacency
        self.drones_on_screen: dict[str, list[str]] = {}

    def _calculate_positions(
        self, width:int, height: int
        ) -> dict[str, tuple[int, int]]:
        """Distribute the nodes on the screen using basic circular format"""
        positions = {}
        zones = list(self.graph.zones.keys())
        total = len(zones)

        center_x, center_y = width // 2, height // 2
        
        padding = 30
        radius = min(width, height) * 0.28

        for i, zone_name in enumerate(zones):
            angle = (2 * math.pi * i) / total if total > 0 else 0
            x = int(center_x + radius * math.cos(angle))
            y = int(center_y + radius * math.sin(angle))
            positions[zone_name] = (x, y)

        return positions

    def update(self, turn_line: str) -> None:
        """Procesa el string del turno y guarda dónde está cada dron (NO DIBUJA)."""
        self.drones_on_screen.clear()

        if not turn_line.strip():
            return

        moves: list[str] = turn_line.strip().split()
        for move in moves:
            parts: list[str] = move.split("-")

            if len(parts) == 2:
                # Movimiento simple a una zona: "D1-Z1"
                drone, zone = parts
                if zone not in self.drones_on_screen:
                    self.drones_on_screen[zone] = []
                    self.drones_on_screen[zone].append(drone)

            elif len(parts) == 3:
                # Movimiento en tránsito por una conexión: "D1-Z1-Z2"
                drone, zone_org, zone_dst = parts
                connection_key = f"{zone_org}-{zone_dst}"
                if connection_key not in self.drones_on_screen:
                    self.drones_on_screen[connection_key] = []
                    self.drones_on_screen[connection_key].append(drone)

    def draw(self, surface: pygame.Surface) -> None:
        """Dibuja el grafo Y los drones sobre la superficie útil recibida."""
        width = surface.get_width()
        height = surface.get_height()
        pos = self._calculate_positions(width, height)

        node_positions = self._calculate_positions(width, height)

        # 1. Dibujar Aristas
        for zone_name in self.graph.zones.keys():
            start_pos = node_positions[zone_name]
            for adjacency in self.node_adjacency.get(zone_name, []):
                if adjacency in node_positions:
                    end_pos = node_positions[adjacency]
                    pygame.draw.line(surface, COLOR_EDGE, start_pos, end_pos, 2)

        # 2. Dibujar Nodos y su Texto
        for zone_name, pos in node_positions.items():
            zone_obj: Zone = self.graph.zones[zone_name]
            color_str: str = zone_obj.color
            node_color: tuple[int, ...] = (
                Palette.get_rgb(color_str) if color_str else COLOR_NODE
            )

            if zone_obj.name == self.graph.start_zone:
                drone_info = f"[D {zone_obj.occupation}/{self.graph.nb_drones}]"
            elif zone_obj.name == self.graph.end_zone:
                drone_info = f"[D {zone_obj.occupation}/{self.graph.nb_drones}]"
            else:
                drone_info = f"[D {zone_obj.occupation}/{zone_obj.capacity}]"

            pygame.draw.circle(surface, node_color, pos, 8)

            z_type: str = TypeLetter[zone_obj.zone_type].value
            render_text: list[str] = [
                f"[{zone_name.upper()}]-{z_type}",
                f"[C: {zone_obj.cost}]",
                drone_info,
            ]

            y_offset: int = 15
            for r_line in render_text:
                txt: pygame.Surface = self.font.render(r_line, True, COLOR_TEXT)
                surface.blit(txt, (pos[0] + 25, pos[1] - y_offset))
                y_offset -= 15

        # 3. Dibujar Drones del Turno Actual (Capas superiores)
        for ubication, drones in self.drones_on_screen.items():
            # Determinar la posición X, Y donde se pintarán los drones
            if ubication in node_positions:
                # El dron está dentro de un nodo
                pos_dron = node_positions[ubication]
            else:
                # El dron está en tránsito entre dos nodos (ej: "Z1-Z2")
                zones = ubication.split("-")
                if len(zones) == 2 and zones[0] in node_positions and zones[1] in node_positions:
                    org_x, org_y = node_positions[zones[0]]
                    dst_x, dst_y = node_positions[zones[1]]
                    # Punto medio de la línea
                    pos_dron = (int((org_x + dst_x) / 2), int((org_y + dst_y) / 2))
                else:
                    continue

            # Dibujar el/los drones en el punto determinado
            info_drones_str = ",".join(drones)
            
            # Círculo visual del dron
            pygame.draw.circle(surface, COLOR_DRONE, pos_dron, 20, 2)
            
            # Texto con los identificadores de los drones
            # txt_dron = self.font.render(info_drones_str, True, (0, 0, 0))
            # rect_txt = txt_dron.get_rect(center=pos_dron)
            # surface.blit(txt_dron, rect_txt)


