import factory
from deps_unified_data.model import (
    AppliedTransformation,
    ElementId,
    TransformationParameters,
)
from factory import fuzzy

from deps_unifier.application.unified_data_service.preprocessed_images import (
    Image,
    PreprocessedImages,
)

__all__ = [
    "ImageFactory",
    "PreprocessedImagesFactory",
]


class TransformationParametersFactory(factory.Factory):
    class Meta:
        model = TransformationParameters

    args: tuple = factory.LazyAttribute(lambda o: tuple(f"arg{i}" for i in range(3)))
    kwargs: dict = factory.LazyAttribute(lambda o: {f"kwarg{i}": i for i in range(3)})


class AppliedTransformationFactory(factory.Factory):
    class Meta:
        model = AppliedTransformation

    name: str = factory.Faker("file_name", category="image")
    parameters: TransformationParameters = factory.SubFactory(TransformationParametersFactory)


class ImageFactory(factory.Factory):
    class Meta:
        model = Image

    original_image_id: ElementId = factory.LazyFunction(ElementId)
    blob_name: str = factory.Faker("file_path", depth=3, category="image")
    width: int = fuzzy.FuzzyInteger(low=1)
    height: int = fuzzy.FuzzyInteger(low=1)


class PreprocessedImagesFactory(factory.Factory):
    class Meta:
        model = PreprocessedImages

    transformation: AppliedTransformation = factory.SubFactory(AppliedTransformationFactory)
    images: list[Image] = factory.List([factory.SubFactory(ImageFactory) for _ in range(3)])
