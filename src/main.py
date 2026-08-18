from parser import (
    parse_map, ParsingError, SimulationValidationError, build_graph
)
from graph import Graph
from pathfinder import PathError
from simulation import Simulation


def fly_in():
    try:
        simulation_dict: dict = parse_map("01_linear_path.txt")
        the_graph: Graph = build_graph(simulation_dict)
        the_simulation: Simulation = Simulation(
            the_graph, simulation_dict['nb_drones']
            )
        the_simulation.simulation_exe()
    except ParsingError as e:
        print(f"An error ocurred while parsing: {e}")
    except SimulationValidationError as e:
        print(f"Simulation data is not valid: {e}")
    except PathError as e:
        print(f"An error ocurred while finding the path: {e}")


if __name__ == "__main__":
    fly_in()
