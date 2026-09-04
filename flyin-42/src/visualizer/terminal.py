from typing import NamedTuple
from graph import Graph, ZoneType
import time
import textwrap


class VisualizerError(Exception):
    """Custom exception for zone errors."""
    pass


class ColorData(NamedTuple):
    ansi: str
    rgb: tuple[int, int, int]


class Palette:
    # Mapeo de nombres de color del parser a ANSI y RGB
    COLORS: dict[str, ColorData] = {
        "red": ColorData(ansi="\033[31m", rgb=(239, 68, 68)),
        "green": ColorData(ansi="\033[32m", rgb=(34, 197, 94)),
        "blue": ColorData(ansi="\033[34m", rgb=(59, 130, 246)),
        "yellow": ColorData(ansi="\033[33m", rgb=(234, 179, 8)),
        "gray": ColorData(ansi="\033[90m", rgb=(107, 114, 128)),
        "purple": ColorData(ansi="\033[35m", rgb=(168, 85, 247)),
        "cyan": ColorData(ansi="\033[36m", rgb=(6, 182, 212)),
        "default": ColorData(ansi="\033[0m", rgb=(200, 200, 200)),
    }
    RESET_ANSI: str = "\033[0m"

    @classmethod
    def get_ansi(cls, color_name: str | None) -> str:
        if not color_name or color_name not in cls.COLORS:
            return cls.COLORS["default"].ansi
        return cls.COLORS[color_name].ansi

    @classmethod
    def get_rgb(cls, color_name: str | None) -> tuple[int, int, int]:
        if not color_name or color_name not in cls.COLORS:
            return cls.COLORS["default"].rgb
        return cls.COLORS[color_name].rgb


def colorize_line(line_to_print: str, the_graph: Graph) -> str:
    """Take the line to print from simulation() and apply ANSI color"""
    drone_moves: list[str] = line_to_print.split()
    colored_line: list[str] = []
    time.sleep(0.3)
    for move in drone_moves:
        items: list[str] = move.split('-')
        if len(items) == 2:
            zone_color: str | None = the_graph.zones[items[1]].color
            zone_color_ansi = Palette.get_ansi(zone_color)
            colored_move: str = (
                items[0] + '-' + zone_color_ansi +
                items[1] + Palette.RESET_ANSI
                )
            colored_line.append(colored_move)
        else:
            colored_line.append(move)

    return " ".join(colored_line)


def print_formated_line(line_to_print: str,
                        turns: int,
                        the_graph: Graph) -> None:
    """Print the line with color and format for display 'terminal'"""
    turn_prefix: str = f"Turn N.{turns} - "
    prefix_width: int = len(turn_prefix)
    colored_moves: str = colorize_line(line_to_print, the_graph)
    formatted_turn: str = textwrap.fill(
        colored_moves,
        width=100,
        initial_indent=turn_prefix,
        subsequent_indent=" " * prefix_width
    )
    print(formatted_turn)


def print_simulation_info(nb_drones: int, the_graph: Graph) -> None:
    """
    Print formatted simulation dashboard
    when terminal display is enabled.
    """
    c_title: str = Palette.get_ansi('cyan') + "\033[1m"
    c_border: str = Palette.get_ansi('blue')
    c_label: str = Palette.get_ansi('white') + "\033[1m"
    c_value: str = Palette.get_ansi('yellow') + "\033[1m"
    c_warn: str = Palette.get_ansi('red') + "\033[1m"
    reset: str = Palette.RESET_ANSI
    total_zones: int = len(the_graph.zones)
    restricted_zones: list[str] = [
        name for name, zone in the_graph.zones.items()
        if zone.zone_type == ZoneType.RESTRICTED
    ]
    rz_count: int = len(restricted_zones)
    header_text: str = " FLY-IN SIMULATION DASHBOARD "
    print(f"\n{c_border}╔{'═' * 48}╗{reset}")
    print(f"{c_border}║{reset}{c_title}{header_text:^48}"
          f"{reset}{c_border}║{reset}")
    print(f"{c_border}╠{'═' * 30}╦{'═' * 17}╣{reset}")
    metrics: list[tuple[str, str]] = [
        ("Drones in simulation", str(nb_drones)),
        ("Total zones", str(total_zones)),
        ("Restricted zones count", str(rz_count))
    ]
    for label, val in metrics:
        val_color: str = (
            c_warn if label == "Restricted zones count"
            and rz_count > 0 else c_value
        )
        print(
            f"{c_border}║{reset} {c_label}{label:<28}{reset} "
            f"{c_border}║{reset} {val_color}{val:>15}{reset} "
            f"{c_border}║{reset}"
        )
    print(f"{c_border}╚{'═' * 30}╩{'═' * 17}╝{reset}")
    if rz_count > 0:
        print(f"\n{c_warn}⚠ RESTRICTED ZONES IDENTIFIED:{reset}")
        for rz in restricted_zones:
            print(f"  {c_border}•{reset} {c_warn}{rz}{reset}")
    print()
