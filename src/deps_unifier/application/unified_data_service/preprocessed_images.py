from deps_unified_data.model import AppliedTransformation, ElementId

from deps_unifier.domain.guards import Guard, ImmutableCheck

__all__ = [
    "Image",
    "PreprocessedImages",
]


class Image:
    blob_name = Guard[str](str, ImmutableCheck())
    width = Guard[int](int, ImmutableCheck())
    height = Guard[int](int, ImmutableCheck())
    original_image_id = Guard[ElementId](ElementId, ImmutableCheck())

    def __init__(self, original_image_id: ElementId, blob_name: str, width: int, height: int) -> None:
        self.original_image_id = original_image_id
        self.blob_name = blob_name
        self.width = width
        self.height = height

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, Image)
            and self.original_image_id == other.original_image_id
            and self.blob_name == other.blob_name
        )


class PreprocessedImages:
    transformation = Guard[AppliedTransformation](AppliedTransformation, ImmutableCheck())
    images = Guard[list[Image]](list, ImmutableCheck())

    def __init__(self, transformation: AppliedTransformation, images: list[Image]) -> None:
        self.transformation = transformation
        self.images = images
