import sys
import math
import pygame
from graph import Graph, Zone, ZoneType, Connection
from .terminal import Palette
from enum import Enum

class TypeLetter(str, Enum):
    """Enumeration for type of zone"""
    normal = "N"
    blocked = "B"
    restricted = "R"
    priority = "P"

COLOR_BG = (30, 30, 46)          # Fondo oscuro
COLOR_EDGE = (100, 114, 125)     # Conexiones / Aristas
COLOR_NODE = (88, 91, 112)       # Nodos normales
COLOR_RESTRICTED = (243, 139, 168) # Zonas restringidas
COLOR_DRONE = (166, 227, 161)    # Drones (Verde)
COLOR_TEXT = (205, 214, 244) # texto




class GuiVisualizer:
    """Represents the graphical user interface"""
    def __init__(self, the_graph: Graph, width: int = 1000, height: int = 800):
        pygame.init()
        pygame.font.init()

        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Fly-in Drone Simulation")

        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.graph = the_graph

        self.node_positions: dict[str, tuple[int, int]] = (
            self._calculate_positions()
        )
        self.node_adjacency: dict[str, list[str]] = self.graph.adjacency

    def _calculate_positions(self) -> dict[str, tuple[int, int]]:
        """Distribute the nodes on the screen using basic circular format"""
        positions = {}
        zones = list(self.graph.zones.keys())
        total = len(zones)

        center_x, center_y = self.width // 2, self.height // 2
        
        # El radio máximo debe ser la MITAD de la pantalla menos un margen (padding)
        offset_left: int = 500
        padding: int = 10
        radius: int = (min(self.width - offset_left, self.height) // 3) - padding

        for i, zone_name in enumerate(zones):
            angle = (2 * math.pi * i) / total if total > 0 else 0
            x = int(center_x + radius * math.cos(angle))
            y = int(center_y + radius * math.sin(angle))
            positions[zone_name] = (x, y)

        return positions

    def show_graph(self) -> None:
        """Print the initial graph in the pygame window"""
        self.screen.fill(COLOR_BG)

        for zone_name in self.graph.zones.keys():
            start_pos = self.node_positions[zone_name]
            for adjacency in self.node_adjacency[zone_name]:
                end_pos = self.node_positions[adjacency]
                pygame.draw.line(
                    self.screen, COLOR_EDGE, start_pos, end_pos, 2
                    )

        for zone_name, pos in self.node_positions.items():
            zone_obj: Zone = self.graph.zones[zone_name]
            color_str: str = zone_obj.color 
            node_color: tuple[int, ...] = (
                Palette.get_rgb(color_str) if color_str else COLOR_NODE
            )
            drone_info: str = ""
            if zone_obj.name == self.graph.start_zone:
                drone_info = f"[D {zone_obj.occupation}/{self.graph.nb_drones}]"
            elif zone_obj.name == self.graph.end_zone:
                drone_info = f"[D {zone_obj.occupation}/{self.graph.nb_drones}]"
            else:
                drone_info = f"[D {zone_obj.occupation}/{zone_obj.capacity}]"

            pygame.draw.circle(self.screen, node_color, pos, 20)
            z_type: str = TypeLetter[zone_obj.zone_type].value
            render_text: list[str] = [
                f"[{zone_name.upper()}]-{z_type}",
                f"[C: {zone_obj.cost}]",
                drone_info
            ]
            y: int = 15
            for r_line in render_text:
                y += -25
                txt: pygame.Surface = self.font.render(r_line, True, COLOR_TEXT)
                self.screen.blit(txt, (pos[0] + 25, pos[1] - y)) # que son estos numeros?
        pygame.display.flip()

    def update(self, turn_line: str, delay_ms: int = 500) -> None:
        """
        Parse the turn, re-draw the scene and
        keeps the display window alive
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        self.show_graph()
        drone_positions: dict[str, str] = {}
        if turn_line.strip():
            moves: list[str] = turn_line.strip().split()
            for move in moves:
                parts: list[str] = move.split('-')
                if len(parts) == 2:
                    drone, zone = move.split('-')
                    drone_positions[zone] = (
                        drone_positions.get(zone, [])
                        + [drone]
                    )
                elif len(parts) == 3:
                    drone, zone_org, zone_dst = move.split('-')
                    connection: str = f"{zone_org}-{zone_dst}"
                    drone_positions[connection] = (
                        drone_positions.get(connection, []) + [drone]
                    )
            for location, drones in drone_positions.items():
                if location in self.graph.zones:
                    pos: tuple[int, int] = self.node_positions[location]
                    occ: int = self.graph.zones[location].occupation 
                    cap: int = self.graph.zones[location].capacity
                else:
                    zone_org, zone_dst = location.split('-')
                    org_x, org_y = self.node_positions[zone_org]
                    dst_x, dst_y = self.node_positions[zone_dst]
                    mid_x = int((org_x + dst_x) / 2)
                    mid_y = int((org_y + dst_y) / 2)
                    pos: tuple[int, int] = mid_x, mid_y
                    c_obj: Connection = next(
                        (
                        c for c in self.graph.connections if c.get_name() == location
                        ), None
                        )
                    occ: int = c_obj.occupation
                    cap: int = c_obj.max_link_capacity
                drones_info: str = f"[D {occ}/{cap}]"
                pygame.draw.circle(self.screen, COLOR_DRONE, pos, 12)
                drone_txt: pygame.Surface = (
                    self.font.render(drones_info, True, COLOR_DRONE)
                )
                self.screen.blit(drone_txt, (pos[0] - 8, pos[1] - 7))

            pygame.display.flip()
            pygame.time.wait(delay_ms)

    def keep_open(self) -> None:
        """Keep display window open at the end of the simulation"""
        running: bool = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
        pygame.quit()