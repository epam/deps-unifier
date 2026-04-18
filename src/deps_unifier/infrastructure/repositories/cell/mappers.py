from typing import Any

from deps_unified_data import Cell, CellCoordinates, ElementId, Word

__all__ = ["CellMapper"]


class CellMapper:
    @staticmethod
    def to_dict(cell: Cell) -> dict[str, Any]:
        result = {"table_id": cell.table_id.value}
        result.update(CellCoordinatesMapper.to_dict(cell.coordinates))

        if cell.value:
            result.update(WordMapper.to_dict(cell.value))

        return result

    @staticmethod
    def from_dict(cell_dict: dict[str, Any]) -> Cell:
        cell = Cell(table_id=ElementId(cell_dict["table_id"]), coordinates=CellCoordinatesMapper.from_dict(cell_dict))
        if cell_dict["value"] is not None and cell_dict["confidence"] is not None:
            cell.value = WordMapper.from_dict(cell_dict)

        return cell


class WordMapper:
    @staticmethod
    def to_dict(word: Word) -> dict[str, Any]:
        return {
            "value": word.content,
            "confidence": word.confidence,
        }

    @staticmethod
    def from_dict(word_dict: dict[str, Any]) -> Word:
        return Word(
            content=word_dict["value"],
            confidence=word_dict["confidence"],
        )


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
