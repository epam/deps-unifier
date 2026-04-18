import json
from typing import Any

from deps_unified_data import (
    AppliedTransformation,
    Bbox,
    Cell,
    CellCoordinates,
    ElementId,
    ElementOrder,
    ElementType,
    Image,
    PositionalText,
    Table,
    TransformationParameters,
    UnifiedData,
    Word,
    WordBox,
)

from deps_unifier.domain.exceptions import UnifierException


class UnifiedDataMapper:
    @staticmethod
    def to_dict(udata: UnifiedData) -> dict[str, Any]:
        images = [ImageMapper.to_dict(image) for image in udata.images]
        positional_texts = [PositionalTextMapper.to_dict(ptext) for ptext in udata.positional_texts]
        tables = [TableMapper.to_dict(table) for table in udata.tables]
        order = [ElementOrderMapper.to_dict(element_order) for element_order in udata.order]

        return {
            "document_id": udata.document_id,
            "images": images,
            "positional_texts": positional_texts,
            "tables": tables,
            "order": order,
        }

    @staticmethod
    def from_dict(udata: dict[str, Any]) -> UnifiedData:
        return UnifiedData(
            document_id=str(udata["document_id"]),
            images=[ImageMapper.from_dict(image_dict) for image_dict in udata["images"]],
            positional_texts=[PositionalTextMapper.from_dict(ptext) for ptext in udata["positional_texts"]],
            tables=[TableMapper.from_dict(table) for table in udata["tables"]],
            order=[ElementOrderMapper.from_dict(element_order) for element_order in udata["order"]],
        )

    @staticmethod
    def to_json(udata: UnifiedData) -> bytes:
        udata_dict = UnifiedDataMapper.to_dict(udata)
        udata_json = json.dumps(udata_dict)

        return udata_json.encode()

    @staticmethod
    def from_json(udata: bytes) -> UnifiedData:
        try:
            udata_dict = json.loads(udata)
        except json.JSONDecodeError:
            raise UnifierException("Incorrect json")

        return UnifiedDataMapper.from_dict(udata_dict)


class ImageMapper:
    @staticmethod
    def to_dict(image: Image) -> dict[str, Any]:
        image_dict = {
            "id": image.id.value,
            "page": image.page,
            "blob_name": image.blob_name,
            "width": image.width,
            "height": image.height,
        }
        if image.original_image_id:
            image_dict["original_image_id"] = image.original_image_id.value
        if image.applied_transformation:
            image_dict["applied_transformation"] = AppliedTransformationMapper.to_dict(image.applied_transformation)

        return image_dict

    @staticmethod
    def from_dict(image_dict: dict[str, Any]) -> Image:
        image = Image(
            id_=ElementId(image_dict["id"]),
            page=image_dict["page"],
            blob_name=image_dict["blob_name"],
            width=image_dict["width"],
            height=image_dict["height"],
        )
        if applied_transformation := image_dict.get("applied_transformation"):
            image.applied_transformation = AppliedTransformationMapper.from_dict(applied_transformation)
        if original_image_id := image_dict.get("original_image_id"):
            image.original_image_id = ElementId(original_image_id)

        return image


class AppliedTransformationMapper:
    @staticmethod
    def to_dict(transformation: AppliedTransformation) -> dict[str, Any]:
        return {
            "name": transformation.name,
            "parameters": TransformationParametersMapper.to_dict(transformation.parameters),
        }

    @staticmethod
    def from_dict(transformation_dict: dict[str, Any]) -> AppliedTransformation:
        return AppliedTransformation(
            name=transformation_dict["name"],
            parameters=TransformationParametersMapper.from_dict(transformation_dict["parameters"]),
        )


class TransformationParametersMapper:
    @staticmethod
    def to_dict(parameters: TransformationParameters) -> dict[str, Any]:
        return {
            "args": parameters.args,
            "kwargs": parameters.kwargs,
        }

    @staticmethod
    def from_dict(parameters_dict: dict[str, Any]) -> TransformationParameters:
        return TransformationParameters(
            args=tuple(parameters_dict["args"]),
            kwargs=parameters_dict["kwargs"],
        )


class PositionalTextMapper:
    @staticmethod
    def to_dict(ptext: PositionalText) -> dict[str, Any]:
        wordboxes = [WordBoxMapper.to_dict(wordbox) for wordbox in ptext.wordboxes]
        ptext_dict = {
            "id": ptext.id.value,
            "page": ptext.page,
            "wordboxes": wordboxes,
        }
        if ptext.image_id:
            ptext_dict["image_id"] = ptext.image_id.value

        return ptext_dict

    @staticmethod
    def from_dict(ptext_dict: dict[str, Any]) -> PositionalText:
        wordboxes = [WordBoxMapper.from_dict(wordbox_dict) for wordbox_dict in ptext_dict["wordboxes"]]
        ptext = PositionalText(
            id_=ElementId(ptext_dict["id"]),
            page=ptext_dict["page"],
            wordboxes=wordboxes,
        )
        if image_id := ptext_dict.get("image_id"):
            ptext.image_id = ElementId(image_id)

        return ptext


class WordBoxMapper:
    @staticmethod
    def to_dict(wordbox: WordBox) -> dict[str, Any]:
        word = WordMapper.to_dict(wordbox.word)
        if wordbox.bbox:
            bbox = BboxMapper.to_dict(wordbox.bbox)

            return {"word": word, "bbox": bbox}

        return {"word": word}

    @staticmethod
    def from_dict(wordbox_dict: dict[str, Any]) -> WordBox:
        wordbox = WordBox(word=WordMapper.from_dict(wordbox_dict["word"]))
        if bbox := wordbox_dict.get("bbox"):
            wordbox.bbox = BboxMapper.from_dict(bbox)

        return wordbox


class WordMapper:
    @staticmethod
    def to_dict(word: Word) -> dict[str, Any]:
        return {
            "content": word.content,
            "confidence": word.confidence,
        }

    @staticmethod
    def from_dict(word_dict: dict[str, Any]) -> Word:
        return Word(
            content=word_dict["content"],
            confidence=word_dict["confidence"],
        )


class BboxMapper:
    @staticmethod
    def to_dict(bbox: Bbox) -> dict[str, float]:
        return {
            "x": bbox.x,
            "y": bbox.y,
            "w": bbox.w,
            "h": bbox.h,
        }

    @staticmethod
    def from_dict(bbox_dict: dict[str, float]) -> Bbox:
        return Bbox(
            x=bbox_dict["x"],
            y=bbox_dict["y"],
            w=bbox_dict["w"],
            h=bbox_dict["h"],
        )


class TableMapper:
    @staticmethod
    def to_dict(table: Table) -> dict[str, Any]:
        table_dict = {
            "id": table.id.value,
            "page": table.page,
            "max_column": table.max_column,
            "max_row": table.max_row,
        }
        if table.coordinates:
            coordinates = BboxMapper.to_dict(table.coordinates)
            table_dict["coordinates"] = coordinates
        if table.name:
            table_dict["name"] = table.name

        return table_dict

    @staticmethod
    def from_dict(table_dict: dict[str, Any]) -> Table:
        table = Table(
            id_=ElementId(table_dict["id"]),
            page=table_dict["page"],
            max_column=table_dict["max_column"],
            max_row=table_dict["max_row"],
        )
        if coordinates := table_dict.get("coordinates"):
            table.coordinates = BboxMapper.from_dict(coordinates)
        if name := table_dict.get("name"):
            table.name = name

        return table


class CellMapper:
    @staticmethod
    def to_dict(cell: Cell) -> dict[str, Any]:
        coordinates = CellCoordinatesMapper.to_dict(cell.coordinates)
        if cell.value:
            value = WordMapper.to_dict(cell.value)
            return {"value": value, "coordinates": coordinates}

        return {"coordinates": coordinates}

    @staticmethod
    def from_dict(cell_dict: dict[str, Any]) -> Cell:
        cell = Cell(coordinates=CellCoordinatesMapper.from_dict(cell_dict["coordinates"]))
        if value := cell_dict.get("value"):
            cell.value = WordMapper.from_dict(value)

        return cell


class CellCoordinatesMapper:
    @staticmethod
    def to_dict(coordinates: CellCoordinates) -> dict[str, int]:
        return {
            "column": coordinates.column,
            "row": coordinates.row,
            "column_span": coordinates.column_span,
            "row_span": coordinates.row_span,
        }

    @staticmethod
    def from_dict(coordinates_dict: dict[str, Any]) -> CellCoordinates:
        return CellCoordinates(
            column=coordinates_dict["column"],
            row=coordinates_dict["row"],
            column_span=coordinates_dict["column_span"],
            row_span=coordinates_dict["row_span"],
        )


class ElementOrderMapper:
    @staticmethod
    def to_dict(element: ElementOrder) -> dict[str, Any]:
        return {
            "type": element.type_.value,
            "index": element.index,
        }

    @staticmethod
    def from_dict(element_dict: dict[str, Any]) -> ElementOrder:
        return ElementOrder(
            type_=ElementType(element_dict["type"]),
            index=element_dict["index"],
        )
