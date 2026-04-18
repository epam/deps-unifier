from deps_unifier.domain.guards import Guard, ImmutableCheck, LengthCheck

__all__ = [
    "DocumentTypeId",
]


class DocumentTypeId:
    id = Guard[str](str, ImmutableCheck(), LengthCheck())

    def __init__(self, id_: str) -> None:
        self.id = id_

    def __eq__(self, other: object) -> bool:
        return isinstance(other, DocumentTypeId) and other.id == self.id
