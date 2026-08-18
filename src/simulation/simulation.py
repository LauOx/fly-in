from pathfinder import find_path
from graph import Graph, Drone, ZoneType


class Simulation:
    """Represent the simulation of drones moving through a graph of zones."""
    def __init__(self, the_graph: Graph, nb_drones: int) -> None:
        self.graph: Graph = the_graph
        self.start: str = the_graph.start_zone
        self.end: str = the_graph.end_zone
        self.turns: int = 0
        self.nb_drones: int = nb_drones
        self.active_drones: list[Drone] = self.create_drones()
        self.drones_delivered: list[Drone] = []

    def create_drones(self) -> list[Drone]:
        """Create a list of drones starting at the start zone."""
        ret_list: list[Drone] = []
        i: int = 1
        for _ in range(self.nb_drones):
            ret_list.append(Drone(str(i), self.start, self.end))
            i += 1
        return ret_list

    def simulation_exe(self) -> None:
        """
        Execute the simulation until all drones reach the goal hub
        and print the moves of each turn.
        """
        while self.active_drones:
            self.turns += 1
            moves_in_turn: list[str] = []
            arrived_this_turn: list[Drone] = []
            for drone in self.active_drones:
                if drone.turns_remining > 0:
                    drone.turns_remining -= 1
                    drone.current_location = drone.next_zone
                    drone.next_zone = None
                    moves_in_turn.append(
                        f"D{drone.name}-{drone.current_location}"
                        )
                    if drone.current_location == self.end:
                        arrived_this_turn.append(drone)
                else:
                    if not drone.path:
                        drone.path = (
                            find_path(self.graph, self.start, self.end)
                        )
                    drone.next_zone = (
                        drone.path[drone.path.index(
                            drone.current_location
                            ) + 1]
                        )
                    count_in_zone: int = sum(
                        1 for d in self.active_drones
                        if d.current_location == drone.next_zone
                        or (d.next_zone == drone.next_zone
                            and d.turns_remining > 0)
                        )
                    next_zone_capacity: int = (
                        self.graph.zones[drone.next_zone].capacity
                    )
                    next_zone_available: bool = (
                        count_in_zone < next_zone_capacity
                        )
                    if next_zone_available:
                        next_zone_type: str = (
                            self.graph.zones[drone.next_zone].zone_type
                        )
                        if next_zone_type == ZoneType.RESTRICTED:
                            drone.turns_remining = 1
                            connection: str = (
                                    self.graph.get_connection_name(
                                        drone.current_location,
                                        drone.next_zone
                                        )
                                    )
                            drone.current_location = connection
                            moves_in_turn.append(f"D{drone.name}-{connection}")
                        else:
                            drone.current_location = drone.next_zone
                            drone.next_zone = None
                            moves_in_turn.append(
                                f"D{drone.name}-{drone.current_location}"
                                )
                            if drone.current_location == self.end:
                                arrived_this_turn.append(drone)
            line_to_print = " ".join(moves_in_turn)
            print(line_to_print)
            for drone in arrived_this_turn:
                self.active_drones.remove(drone)
                self.drones_delivered.append(drone)
