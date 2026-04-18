from deps_unifier.domain.guards import Guard, ImmutableCheck, LengthCheck

__all__ = [
    "Tenant",
]


class Tenant:
    id = Guard[str](str, ImmutableCheck(), LengthCheck())

    def __init__(self, id_: str) -> None:
        self.id = id_

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Tenant) and self.id == other.id
