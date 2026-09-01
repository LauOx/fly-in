from parser import (
    parse_map, ParsingError, SimulationValidationError, build_graph
)
from graph import Graph
from pathfinder import PathError
from simulation import Simulation
from typing import Any
from visualizer import print_simulation_info, Controller
import argparse
import pygame


def parse_args() -> argparse.Namespace:
    """Parse arguments and get type of visualization"""
    parser = argparse.ArgumentParser(
        description="Fly-in Drone Routing Simulation"
        )
    # Argumento obligatorio: el archivo del mapa
    parser.add_argument("map_file", type=str, help="Map path")

    # Flag opcional para la visualización
    parser.add_argument(
        "--display",
        choices=["none", "terminal", "gui"],
        default="none",
        help="Visualization mode: none (by default), terminal, o gui"
    )
    return parser.parse_args()


def fly_in() -> None:
    args: list[str] = parse_args()
    the_map: str = args.map_file
    display_mode: str = args.display
    try:
        simulation_dict: dict[str, Any] = parse_map(the_map)
        the_graph: Graph = build_graph(simulation_dict)
        the_simulation: Simulation = Simulation(the_graph)
        if display_mode == 'terminal':
            print_simulation_info(simulation_dict["nb_drones"], the_graph)
        gui: Controller = Controller(the_graph, the_simulation) if display_mode == "gui" else None
        the_simulation.simulation_exe(display_mode, gui)
    except ParsingError as e:
        print(f"ParsingError - {e}")
    except SimulationValidationError as e:
        print(f"SimulationValidationError - {e}")
    except PathError as e:
        print(f"PathError - {e}")


if __name__ == "__main__":
    fly_in()
