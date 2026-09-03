from pathfinder import find_path
from graph import Graph, Drone, Zone, ZoneType, Connection
from visualizer import print_formated_line, Controller


class Simulation:
    """Represent the simulation of drones moving through a graph of zones."""
    def __init__(self, the_graph: Graph) -> None:
        self.graph: Graph = the_graph
        self.start: str = the_graph.start_zone
        self.end: str = the_graph.end_zone
        self.turns: int = 0
        self.nb_drones: int = the_graph.nb_drones
        self.active_drones: list[Drone] = self.create_drones()
        self.drones_delivered: list[Drone] = []

    def create_drones(self) -> list[Drone]:
        """Create a list of drones starting at the start zone."""
        ret_list: list[Drone] = []
        i: int = 1
        for _ in range(self.nb_drones):
            ret_list.append(Drone(str(i), self.start, self.end))
            i += 1
            self.graph.zones[self.start].occupation += 1
        return ret_list

    def simulation_exe(self, display_mode: str, gui: Controller) -> None:
        """
        Execute the simulation until all drones reach the goal hub
        and print the moves of each turn.
        """
        self.graph.zones[self.start].occupation = self.graph.nb_drones
        while self.active_drones:
            self.turns += 1
            moves_in_turn: list[str] = []
            arrived_this_turn: list[Drone] = []
            for drone in self.active_drones:
                if drone.turns_remining > 0:
                    drone.turns_remining -= 1
                    if drone.next_zone is not None:
                        connection_obj: Connection = next(
                            (
                                c for c in self.graph.connections
                                if c.get_name() == drone.current_location
                            ), None
                        )
                        if connection_obj:
                            connection_obj.occupation -= 1
                        self.graph.zones[drone.next_zone].occupation += 1
                        drone.current_location = drone.next_zone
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
                    index_nz: int = drone.path.index(
                            drone.current_location
                    ) + 1
                    drone.next_zone = (
                        drone.path[index_nz]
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
                        current_zone: Zone = (
                            self.graph.zones[drone.current_location]
                            )
                        next_zone: Zone = (
                            self.graph.zones[drone.next_zone]
                        )
                        if next_zone_type == ZoneType.RESTRICTED:
                            drone.turns_remining = 1
                            connection: str = (
                                    self.graph.get_connection_name(
                                        drone.current_location,
                                        drone.next_zone
                                        )
                                    )
                            connection_obj: Connection | None = next(
                                (
                                    c for c in self.graph.connections
                                    if c.get_name() == connection
                                    ), None
                                    )
                            current_zone.occupation -= 1
                            if connection_obj:
                                connection_obj.occupation += 1
                            drone.current_location = connection
                            moves_in_turn.append(f"D{drone.name}-{connection}")
                        else:
                            if drone.next_zone is not None:
                                current_zone.occupation -= 1
                                next_zone.occupation += 1
                                drone.current_location = drone.next_zone
                            drone.next_zone = None
                            moves_in_turn.append(
                                f"D{drone.name}-{drone.current_location}"
                                )
                            if drone.current_location == self.end:
                                arrived_this_turn.append(drone)
            line_to_print = " ".join(moves_in_turn)
            if display_mode == 'terminal':
                print_formated_line(line_to_print, self.turns, self.graph)
            elif display_mode == 'gui':
                gui.update_turn(line_to_print)
            else:
                print(line_to_print)
                # if display_mode == 'capacity-info':
                #     print(f"Turn {self.turns}:")
                #     if drone.current_location in self.graph.zones:
                #         zone: Zone = self.graph.zones[drone.current_location]
                #         print(f"Zone {zone.name} [{zone.occupation}/{zone.capacity}]")
                #     elif drone.current_location in self.graph.connections:
                #         connection: Connection = (
                #             self.graph.connections[drone.current_location]
                #         )
                #         print(f"Connection {connection.get_name()} [{connection.occupation}/{connection.capacity}]")
                
            for drone in arrived_this_turn:
                self.active_drones.remove(drone)
                self.drones_delivered.append(drone)
        if gui:
            gui.keep_open()
