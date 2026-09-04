import sys
import pygame
from typing import Any
from graph import Graph
from .guiobjects import (
    Panel,
    GraphVisualizer,
    PathVisualizer,
    DataVisualizer,
    TurnVisualizer
)

COLOR_BG = (30, 30, 46)
COLOR_EDGE = (100, 114, 125)
COLOR_NODE = (88, 91, 112)
COLOR_FRAME = (88, 91, 112)
COLOR_RESTRICTED = (243, 139, 168)
COLOR_DRONE = (166, 227, 161)
COLOR_TEXT = (205, 214, 244)


class Controller:
    """
    Represents the main controller of the GUI visualizer.
    It manages the pygame window, panels, and simulation updates
    """
    def __init__(
            self,
            the_graph: Graph,
            the_simulation: Any,
            width: int = 1000,
            height: int = 800,
            ) -> None:
        """
        Initialize the Controller with the graph,
        simulation, and window dimensions
        """
        from simulation import Simulation
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Visualizador de Drones y Grafo")
        self.clock = pygame.time.Clock()
        self.is_running: bool = True
        self.graph = the_graph
        self.simulation: Simulation = the_simulation
        self.graph_visualizer: GraphVisualizer = GraphVisualizer(self.graph)
        self.path_visualizer: PathVisualizer = PathVisualizer(self.graph)
        self.data_visualizer: DataVisualizer = DataVisualizer(self.graph)
        self.turn_visualizer: TurnVisualizer = TurnVisualizer(self.graph)
        self.panels = self.create_panels()

    def create_panels(self) -> list[Panel]:
        """
        Initialize ui panels with following atributes:
        width, height, coordinates in x and y, title and pygame.Surface.
        Returns a list of panels to be displayed in the GUI.
        """
        w, h = self.screen.get_size()
        map_w = int(w * 0.60)
        data_w = w - map_w
        map_h = int(h * 0.75)
        route_h = h - map_h
        data_h = int(h * 0.30)
        turns_h = h - data_h
        graph_panel: Panel = Panel(
            map_w, map_h,
            0, 0,
            "Fly-inn Simulation Graph",
            self.graph_visualizer
            )
        route_panel: Panel = Panel(
            map_w, route_h,
            0, map_h,
            "Dijkstra Path",
            self.path_visualizer
            )
        data_panel: Panel = Panel(
            data_w, data_h,
            map_w, 0,
            "Simulation Data",
            self.data_visualizer
            )
        turns_panel: Panel = Panel(
            data_w, turns_h,
            map_w, data_h,
            "Moves in turn",
            self.turn_visualizer
            )
        return [graph_panel, route_panel, data_panel, turns_panel]

    def update_turn(self, turn_line: str, delay_ms: int = 1000) -> None:
        """Update the visualization for the current turn"""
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
        """Handle pygame events"""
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
        """Run simulation cycle"""
        while self.is_running:
            self.handle_events()
            self.render()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()


# def gui_run(the_graph: Graph, the_simulation: Any) -> None:
#     """Runs the gui visualizer"""
#     app = Controller(
#         1500,
#         800,
#         the_graph,
#         the_simulation)
#     app.run()
