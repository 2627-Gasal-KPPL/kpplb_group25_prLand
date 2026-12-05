"""Reads a command the user typed, such as list."""
from dataclasses import dataclass

USAGE = {"list": "list", "exit": "exit"}


@dataclass(frozen=True)
class Command:
    name: str


def parse_command(text):
    """Turn typed text into a command."""
    words = text.split()
    if len(words) != 1 or words[0] not in USAGE:
        raise ValueError(f"Unknown command. Commands: {', '.join(USAGE.values())}")
    return Command(words[0])
