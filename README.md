*This project has been created as part of the 42 curriculum by lospina-.*

# Fly-in

## Description

Fly-in is a drone routing simulation that navigates multiple drones through a network of connected zones, from a start hub to a goal hub, while respecting movement constraints, zone/connection capacities, and minimizing the total number of simulation turns.

The project models the zone network as a graph, computes optimal routes using a custom implementation of Dijkstra's algorithm, and runs a turn-based simulation engine that schedules drone movements while enforcing all occupancy and timing rules described in the subject (zone capacity, connection capacity, and the special two-turn transit rule for restricted zones).

The project is fully object-oriented and does not rely on any external graph library (no `networkx`, `graphlib`, etc.) — all graph logic (parsing, pathfinding, and simulation) is implemented from scratch.

## Instructions

### Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt` (notably [pydantic](https://docs.pydantic.dev/) for input validation)

### Installation

```bash
make install
```

### Running the simulation

```bash
source .venv/bin/activate
```

```bash
make run
```

By default this runs the simulation against a map file (see the `maps/` directory for example maps of varying difficulty). Edit `Makefile` or pass the map path as needed to run a different map.

### Debugging

```bash
make debug
```

Runs the main script under Python's built-in debugger (`pdb`).

### Linting and type-checking

```bash
make lint
```

Runs `flake8` and `mypy` (with the flags required by the subject) over the whole project.

```bash
make lint-strict
```

Runs the stricter variants (`mypy --strict`) for enhanced checking.

### Cleaning

```bash
make clean
```

Removes `__pycache__`, `.mypy_cache`, and other temporary artifacts.

## Algorithm and Implementation Strategy

### Map parsing

The map file is parsed line by line. Each line is routed to a dedicated validator based on its prefix (`nb_drones`, `start_hub`, `end_hub`, `hub`, `connection`), using [pydantic](https://docs.pydantic.dev/) `BaseModel`s (`NbDronesValidator`, `HubValidator`, `ConnectionValidator`) to validate types, ranges, and custom rules (e.g. zone names cannot contain dashes, zone types must be one of the accepted values, `max_drones`/`max_link_capacity` must be positive integers).

After parsing, the full dataset goes through a second pass of structural validation before a `Graph` is built:
- All zone names must be unique.
- All zone coordinates must be unique.
- Connections cannot be duplicated (`a-b` and `b-a` are treated as the same connection).
- Every connection must reference zones that actually exist in the map.

Only after these checks pass are the `Zone`, `Connection`, and `Graph` objects instantiated.

### Object model

- **`Zone`**: represents a single node in the graph. Stores its name, coordinates, type (`ZoneType` enum: `normal`, `blocked`, `restricted`, `priority`), color, and capacity. The movement cost (1 for `normal`/`priority`, 2 for `restricted`) and accessibility (`is_accessible`, `False` only for `blocked`) are derived from the zone type, not stored redundantly.
- **`Connection`**: represents an edge between two zones. Stores the pair of zone names and its `max_link_capacity`. It can derive its own display name (`zoneA-zoneB`) for use in the simulation output.
- **`Drone`**: represents a single drone. Tracks its current location, its next destination, and how many turns remain before it completes an in-progress move (used for the two-turn transit into `restricted` zones).
- **`Graph`**: the static structure of the map — a dictionary of zones (by name), a list of connections, the start/end zone names, and a precomputed adjacency list (zone name → list of neighboring zone names) for fast neighbor lookups during pathfinding.
- **`Simulation`**: the dynamic engine. Owns the list of active (not yet delivered) and delivered drones, and runs the turn-based loop described below.

### Pathfinding

Routing is implemented as a custom Dijkstra's algorithm (`find_path`), using Python's `heapq` as a priority queue for efficiency instead of a linear scan over unvisited zones.

Key design decisions:
- `blocked` zones are never considered as valid neighbors — they are skipped entirely rather than assigned an artificial cost.
- Edge weight is the **destination zone's** movement cost (1 for `normal`/`priority`, 2 for `restricted`), per the subject's rule that cost depends on the zone being entered.
- **Tie-breaking by `priority` zones**: since `priority` zones cost the same as `normal` zones (1 turn), plain Dijkstra treats them identically. To honor the subject's requirement that priority zones "should be prioritized," the algorithm tracks, alongside each zone's best known distance, the count of `priority` zones used to reach it. When two candidate paths to the same zone have equal total cost, the one with the higher priority-zone count is preferred. The primary criterion always remains the total turn cost — priority is only used to break exact ties, since minimizing total turns is the primary scoring metric.

### Simulation engine

The simulation runs turn by turn until every drone has reached the goal zone. For each turn, and for each still-active drone:

1. **If the drone is mid-transit** (`turns_remaining > 0`, i.e. traveling into a `restricted` zone): the turn counter is decremented. If it reaches 0, the drone arrives — its location updates and the output shows the destination zone. Otherwise, the output shows the connection it is still traveling through.
2. **If the drone is free to move**: its next zone (from its precomputed path) is checked for available capacity — counting both drones currently occupying it and drones that have already reserved it by being mid-transit toward it (so that a two-turn restricted transfer cannot be started unless the destination is guaranteed to be free when the drone arrives, since it cannot wait on the connection). If there is capacity:
   - Into a `normal`/`priority` zone: the drone moves immediately (one turn).
   - Into a `restricted` zone: the drone enters transit (`turns_remaining` set accordingly) and the connection name is reported instead of a zone name.
   
   If there is no capacity, the drone simply waits (it is omitted from that turn's output line, per the subject's format).

All movements that occur in the same turn are collected and printed as a single space-separated line, matching the required output format (`D<ID>-<zone>` / `D<ID>-<connection>`). Drones that reach the goal are moved out of the active list and are no longer processed in subsequent turns.

**Current limitation**: all drones currently compute their path using the same single best route (no dynamic re-routing around congestion yet), which produces a correct but not always optimal "single-file" behavior when zones/connections have limited capacity — drones queue and wait rather than being redistributed across alternative paths.

## Visual Representation

In addition to the plain-text, turn-by-turn movement logs printed to the terminal (matching the format required by the subject), a graphical interface built with **pygame** is provided.

Pygame was a library I had no prior experience with and didn't have time to fully study on my own, unlike the rest of the project. I used AI assistance to get the basics working (setting up the screen and surfaces); from that starting point, the overall design and logic of the interface were implemented based on my own understanding. There are likely more optimized or idiomatic ways to structure this with pygame.

The graphical interface is organized into four panels:

- **Graph view**: displays the drawn graph, with each zone shown in its color (if any), a green circle marking zones that are "active" during the current turn (i.e. receiving drones), and each zone's name, cost, and drone occupancy/capacity.
- **Path panel**: shows the path computed by Dijkstra's algorithm, zone by zone, from start to destination.
- **General info panel**: displays simulation-wide data — number of drones, number of zones, number of restricted zones — updated live with the count of active and delivered drones.
- **Turn panel**: lists the movements made during the current turn and keeps track of the total number of turns elapsed.

The application closes directly from the pygame window.

## Resources

- [Dijkstra's algorithm — Wikipedia](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [Algoritmo de Dijkstra (1) - Teoría de Grafos] (https://www.youtube.com/watch?v=fgdCNuGPJnw)
- [Python `heapq` documentation](https://docs.python.org/3/library/heapq.html)

### AI usage

AI assistance (Claude) was used throughout this project as a tutor rather than a code generator: explanations were requested step by step, pausing to confirm understanding before moving forward. Specific areas where AI helped:

- Clarifying object-oriented design decisions (e.g. why to use an `Enum` instead of subclassing per zone type, why `Connection` should store zone names rather than `Zone` objects, how to split responsibilities between `Graph` and `Simulation`).
- Debugging logic errors in the parser (metadata extraction, bracket handling, pydantic validator syntax) and in the simulation loop (mutating a list while iterating over it, turn-counting off-by-one errors for restricted zone transit, condition ordering when checking zone capacity before committing a drone to a multi-turn move).
- Walking through Dijkstra's algorithm conceptually (priority queues, distance relaxation, path reconstruction via predecessors) before implementation, and designing the tie-breaking rule for `priority` zones.
- Reviewing and testing edge cases (disconnected maps, duplicate coordinates/names, unreachable zones) against custom test maps.
- Setting up the initial pygame basics (screen initialization and surface handling) for the graphical interface, since pygame was a library with no prior experience and no time to study in depth. Once that foundation was in place, the panel layout, data display logic, and overall interface behavior were implemented independently.

All code was written, typed, and debugged by the author; AI-generated explanations were used to build understanding, not copy-pasted as a solution.

AI was also used in the redaction of this README file and docstrings
