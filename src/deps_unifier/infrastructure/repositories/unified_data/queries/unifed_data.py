import json
from typing import Any

from deps_unified_data import ElementType

from deps_unifier.domain.exceptions import UnifierException
from deps_unifier.infrastructure.repositories.unified_data.queries.unified_data_filter import (
    UnifiedDataFilterObject,
)


class UnifiedDataFilterer:
    def __init__(self, unified_data_json: bytes):
        try:
            self._udata_dict = json.loads(unified_data_json)
        except json.JSONDecodeError:
            raise UnifierException("Incorrect json")

    def filter(self, filtering: UnifiedDataFilterObject) -> dict[str, Any]:
        if filtering.pos_text_blob_name:
            image_ids_to_filter_out = self._get_images_ids_by_blob_name(filtering.pos_text_blob_name)
            self._filter_out_positional_text_by_image_ids(image_ids_to_filter_out)

        if filtering.unified_data_types is not None:
            self._filter_out_elements_by_type(filtering.unified_data_types)

        return self._udata_dict

    def _get_images_ids_by_blob_name(self, blob_name: str) -> list[str]:
        return [image["id"] for image in self._udata_dict["images"] if image["blob_name"] == blob_name]

    def _filter_out_positional_text_by_image_ids(self, image_ids_to_filter: list[str]) -> None:
        self._udata_dict["positional_texts"] = [
            ptext
            for ptext in self._udata_dict["positional_texts"]
            if (ptext.get("image_id") and ptext["image_id"] in image_ids_to_filter)
        ]
        self._reindex_order_for(ElementType.POSITIONAL_TEXT, len(self._udata_dict["positional_texts"]))

    def _reindex_order_for(self, element_type: ElementType, element_count: int) -> None:
        index = 0
        for element in self._udata_dict["order"]:
            if element["type"] == element_type.value:
                if index < element_count:
                    element["index"] = index
                    index += 1
                else:
                    self._udata_dict["order"].remove(element)

    def _filter_out_elements_by_type(self, unified_data_types: set[ElementType]) -> None:
        if ElementType.IMAGE not in unified_data_types:
            self._udata_dict["images"].clear()
            self._clear_order_from(ElementType.IMAGE)

        if ElementType.POSITIONAL_TEXT not in unified_data_types:
            self._udata_dict["positional_texts"].clear()
            self._clear_order_from(ElementType.POSITIONAL_TEXT)

        if ElementType.TABLE not in unified_data_types:
            self._udata_dict["tables"].clear()
            self._clear_order_from(ElementType.TABLE)

    def _clear_order_from(self, element_type: ElementType):
        self._udata_dict["order"] = [
            element for element in self._udata_dict["order"] if element["type"] != element_type.value
        ]
