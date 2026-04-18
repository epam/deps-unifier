from deps_unified_data.model import ElementId
from deps_unified_data.serializers import SerializedAppliedTransformation
from pydantic import BaseModel, Field

from deps_unifier.application.unified_data_service.preprocessed_images import (
    Image,
    PreprocessedImages,
)

__all__ = [
    "SerializedPreprocessedImageList",
]


class _SerializedPreprocessedImage(BaseModel):
    original_image_id: str = Field(..., alias="originalImageId")
    blob_name: str = Field(..., alias="blobName")
    width: int
    height: int

    class Config:
        from_attributes = True
        validate_by_name = True

    def to_model(self):
        return Image(
            original_image_id=ElementId(self.original_image_id),
            blob_name=self.blob_name,
            width=self.width,
            height=self.height,
        )

    @classmethod
    def from_model(cls, preprocessed_image: Image) -> "_SerializedPreprocessedImage":
        return cls(
            original_image_id=preprocessed_image.original_image_id.value,
            blob_name=preprocessed_image.blob_name,
            width=preprocessed_image.width,
            height=preprocessed_image.height,
        )


class SerializedPreprocessedImageList(BaseModel):
    transformation: SerializedAppliedTransformation
    images: list[_SerializedPreprocessedImage]

    class Config:
        from_attributes = True
        validate_by_name = True

    def to_model(self) -> PreprocessedImages:
        return PreprocessedImages(
            transformation=self.transformation.to_model(),
            images=[image.to_model() for image in self.images],
        )

    @classmethod
    def from_model(cls, preprocessed_images: PreprocessedImages) -> "SerializedPreprocessedImageList":
        return cls(
            transformation=SerializedAppliedTransformation.from_model(preprocessed_images.transformation),
            images=[_SerializedPreprocessedImage.from_model(image) for image in preprocessed_images.images],
        )
