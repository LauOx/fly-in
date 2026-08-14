from parser import (
    parse_map, ParsingError, SimulationValidationError, build_graph
)
from graph import Graph
from pathfinder import find_path
from simulation import Simulation


def prueba():
    try:
        simulation_dict: dict = parse_map("01_linear_path.txt")
        the_graph: Graph = build_graph(simulation_dict)
        for name, zone in the_graph.zones.items():
            print(name, '->', vars(zone))
        for connection in the_graph.connections:
            print(vars(connection))
        print(f"the path: {find_path(the_graph, the_graph.start_zone, the_graph.end_zone)}")
        the_simulation: Simulation = Simulation(the_graph, simulation_dict['nb_drones'])
        the_simulation.simulation_exe()
    except ParsingError as e:
        print(f"An error ocurred while parsing: {e}")
    except SimulationValidationError as e:
        print(f"Simulation data is not valid: {e}")

if __name__ == "__main__":
    prueba()
