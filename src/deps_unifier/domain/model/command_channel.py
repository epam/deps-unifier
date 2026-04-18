from deps_unifier.constants import DEFAULT_COMMAND_CHANNEL
from deps_unifier.domain.guards import Guard, ImmutableCheck, LengthCheck

__all__ = [
    "CommandChannel",
]


class CommandChannel:
    name = Guard[str](str, ImmutableCheck(), LengthCheck())

    def __init__(self, name: str = DEFAULT_COMMAND_CHANNEL) -> None:
        self.name = name

    def __eq__(self, other: object) -> bool:
        return isinstance(other, CommandChannel) and other.name == self.name
