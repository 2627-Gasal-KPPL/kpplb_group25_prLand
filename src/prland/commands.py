"""Reads a command the user typed, such as open 24."""
from dataclasses import dataclass

USAGE = {
    "list": "list",
    "view": "view <number>",
    "open": "open <number>",
    "merge": "merge <number>",
    "cleanup": "cleanup <number>",
    "history": "history",
    "exit": "exit",
}


@dataclass(frozen=True)
class Command:
    name: str
    number: int | None = None


def parse_command(text):
    """Split typed text into a command name and, when given, a PR number."""
    words = text.split()
    if not words or words[0] not in USAGE:
        raise ValueError(f"Unknown command. Commands: {', '.join(USAGE.values())}")
    name, arguments = words[0], words[1:]
    if not arguments:
        return Command(name)
    if "<number>" not in USAGE[name]:
        raise ValueError(f"Unknown command. Commands: {', '.join(USAGE.values())}")
    return Command(name, parse_number(arguments))


def parse_number(arguments):
    """Turn the words after a command, such as 24 or #24, into a PR number."""
    text = arguments[0].removeprefix("#")
    if len(arguments) > 1 or not text.isdecimal() or int(text) == 0:
        raise ValueError("Please enter a PR number")
    return int(text)
