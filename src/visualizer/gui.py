import sys
import math
import pygame
from typing import Any
from graph import Graph, Zone, ZoneType, Connection
from .terminal import Palette
from enum import Enum
from .guiobjects import Panel, GraphVisualizer, PathVisualizer, DataVisualizer, TurnVisualizer

COLOR_BG = (30, 30, 46)          # Fondo oscuro
COLOR_EDGE = (100, 114, 125)     # Conexiones / Aristas
COLOR_NODE = (88, 91, 112)       # Nodos normales
COLOR_FRAME = (88, 91, 112)       # Nodos normales
COLOR_RESTRICTED = (243, 139, 168) # Zonas restringidas
COLOR_DRONE = (166, 227, 161)    # Drones (Verde)
COLOR_TEXT = (205, 214, 244) # texto


class Controller:
    def __init__(
        self,
        the_graph: Graph,
        the_simulation: Any,
        width: int = 1000,
        height: int = 800,
        ) -> None:
        from simulation import Simulation
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Visualizador de Drones y Grafo")

        self.clock = pygame.time.Clock()
        self.is_running: bool = True
        self.graph = the_graph
        self.simulation = the_simulation

        self.graph_visualizer: GraphVisualizer = GraphVisualizer(self.graph)
        self.path_visualizer = PathVisualizer()
        self.data_visualizer = DataVisualizer()
        self.turn_visualizer = TurnVisualizer()

        self.panels = self.create_panels()
    

    def create_panels(self) -> list[Panel]:
        """Initialize ui panels"""
        w, h = self.screen.get_size() 
        # -----------------------------------------------------------------
        # CALCULOS DE DIMENSIONES (Porcentajes)
        # -----------------------------------------------------------------
        # Anchos principales
        map_w = int(w * 0.60)     # 60% para la columna izquierda (Mapa/Ruta)
        data_w = w - map_w        # 40% para la columna derecha (Datos/Turnos)
        
        # Alturas columna izquierda
        map_h = int(h * 0.75)     # 75% alto para mapa
        route_h = h - map_h       # 25% alto para ruta (debajo del mapa)
        
        # Alturas columna derecha
        data_h = int(h * 0.30)    # 30% alto para datos
        turns_h = h - data_h      # 70% restante para turnos (debajo de datos)

        # -----------------------------------------------------------------
        # CREACIÓN DE Paneles (CONTENEDORES)
        # -----------------------------------------------------------------
        graph_panel: Panel = Panel(
            map_w, map_h, 0, 0, "Fly-inn Simulation Graph", self.graph_visualizer
            )
        route_panel: Panel = Panel(map_w, route_h, 0, map_h, "Djikstra Path", self.path_visualizer)
        data_panel: Panel = Panel(data_w, data_h, map_w, 0, "Simulation Data", self.data_visualizer)
        turns_panel: Panel = Panel(data_w, turns_h, map_w, data_h, "Moves in turn", self.turn_visualizer)

        return [graph_panel, route_panel, data_panel, turns_panel]

    def update_turn(self, turn_line: str, delay_ms: int = 1000) -> None:
        """"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        for panel in self.panels:
            if panel.content and hasattr(panel.content, "update"):
                panel.content.update(turn_line)

        self.render()

        pygame.time.wait(delay_ms)

    def render(self) -> None:
        """Clean pygame window and calls draw method of every panel"""
        self.screen.fill(COLOR_BG)
        for panel in self.panels:
            panel.render()
            self.screen.blit(panel.surface, panel.pos)
        
        pygame.display.flip()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.is_running = False
                pygame.quit()
                sys.exit()

    def keep_open(self) -> None:
        """Keep display window open at the end of the simulation"""
        while self.is_running:
            self.handle_events()
            self.render()
            self.clock.tick(30)

        pygame.quit()
        sys.exit()

    def run(self) -> None:
        while self.is_running:
            self.handle_events()
            self.render()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()


def gui_run(the_graph: Graph, the_simulation: Any) -> None:
    """Runs the gui visualizer"""
    app = Controller(
        1500,
        800,
        the_graph,
        the_simulation)

    app.run()

    


