from typing import Optional

from deps_unified_data import ElementType


class UnifiedDataFilterObject:
    def __init__(self, pos_text_blob_name: str = "", unified_data_types: Optional[set[ElementType]] = None):
        self.pos_text_blob_name = pos_text_blob_name
        self.unified_data_types = unified_data_types
        self._check_attributes()

    def _check_attributes(self):
        if self.pos_text_blob_name:
            if self.unified_data_types is not None and ElementType.POSITIONAL_TEXT not in self.unified_data_types:
                raise RuntimeError("POSITIONAL_TEXT has to be in unified_data_types")
