from deps_unifier.infrastructure.repositories.unified_data.mappers import (
    UnifiedDataMapper,
)

full_udata_dict = {
    "document_id": "94",
    "images": [
        {
            "id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "page": 77,
            "blob_name": "961f043ce7024ae9abfdfa3ede15c4fc",
            "width": 13,
            "height": 81,
        },
        {
            "id": "f4a57166bc764e47bebf5a3f2c81ab6d",
            "page": 77,
            "blob_name": "da9b5c0bb8804e07be2446d215bd7605",
            "width": 13,
            "height": 75,
            "original_image_id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "applied_transformation": {
                "name": "ac5968d18a2d4c9dba68e2ed6d60acc9",
                "parameters": {
                    "args": ("3ef4ebf836fb4050934307b1d8cdea71",),
                    "kwargs": {"348d8e5f51af4087b9b0afc3837ac233": "39941d5462c64aedbbf587ec6b6961e0"},
                },
            },
        },
    ],
    "positional_texts": [
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                    "bbox": {
                        "x": 0.5836914763426369,
                        "y": 0.028954713135527454,
                        "w": 0.21146973501109398,
                        "h": 0.01285531337381976,
                    },
                }
            ],
            "image_id": "e63f7ccc006c4a57b20d824d241ec008",
        }
    ],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
            "coordinates": {
                "x": 0.5836914763426369,
                "y": 0.028954713135527454,
                "w": 0.21146973501109398,
                "h": 0.01285531337381976,
            },
            "name": "1c5e2e04ec8d44889db2374a605f72ab",
        }
    ],
    "order": [
        {"type": "table", "index": 0},
        {"type": "positional_text", "index": 0},
        {"type": "image", "index": 0},
        {"type": "image", "index": 1},
    ],
}

udata_dict_with_table_sell_with_value = {
    "document_id": "94",
    "images": [],
    "positional_texts": [],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
            "coordinates": {
                "x": 0.5836914763426369,
                "y": 0.028954713135527454,
                "w": 0.21146973501109398,
                "h": 0.01285531337381976,
            },
            "name": "1c5e2e04ec8d44889db2374a605f72ab",
        }
    ],
    "order": [
        {"type": "table", "index": 0},
    ],
}

udata_dict_with_table_sell_without_value = {
    "document_id": "94",
    "images": [],
    "positional_texts": [],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
            "coordinates": {
                "x": 0.5836914763426369,
                "y": 0.028954713135527454,
                "w": 0.21146973501109398,
                "h": 0.01285531337381976,
            },
            "name": "1c5e2e04ec8d44889db2374a605f72ab",
        }
    ],
    "order": [
        {"type": "table", "index": 0},
    ],
}

udata_dict_with_table_without_coordinates = {
    "document_id": "94",
    "images": [],
    "positional_texts": [],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
            "name": "1c5e2e04ec8d44889db2374a605f72ab",
        }
    ],
    "order": [
        {"type": "table", "index": 0},
    ],
}

udata_dict_with_table_without_name = {
    "document_id": "94",
    "images": [],
    "positional_texts": [],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
        }
    ],
    "order": [
        {"type": "table", "index": 0},
    ],
}

udata_dict_with_ptext_word = {
    "document_id": "94",
    "images": [],
    "positional_texts": [
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                }
            ],
            "image_id": "e63f7ccc006c4a57b20d824d241ec008",
        }
    ],
    "tables": [],
    "order": [
        {"type": "positional_text", "index": 0},
    ],
}

udata_dict_with_ptext_without_image_id = {
    "document_id": "94",
    "images": [],
    "positional_texts": [
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                }
            ],
        }
    ],
    "tables": [],
    "order": [
        {"type": "positional_text", "index": 0},
    ],
}

udata_dict_with_ptext_bbox = {
    "document_id": "94",
    "images": [],
    "positional_texts": [
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                    "bbox": {
                        "x": 0.5836914763426369,
                        "y": 0.028954713135527454,
                        "w": 0.21146973501109398,
                        "h": 0.01285531337381976,
                    },
                }
            ],
            "image_id": "e63f7ccc006c4a57b20d824d241ec008",
        }
    ],
    "tables": [],
    "order": [
        {"type": "positional_text", "index": 0},
    ],
}

udata_dict_with_image = {
    "document_id": "94",
    "images": [
        {
            "id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "page": 77,
            "blob_name": "961f043ce7024ae9abfdfa3ede15c4fc",
            "width": 13,
            "height": 81,
        },
    ],
    "positional_texts": [],
    "tables": [],
    "order": [
        {"type": "image", "index": 0},
    ],
}

udata_dict_with_transformed_image = {
    "document_id": "94",
    "images": [
        {
            "id": "f4a57166bc764e47bebf5a3f2c81ab6d",
            "page": 77,
            "blob_name": "da9b5c0bb8804e07be2446d215bd7605",
            "width": 13,
            "height": 75,
            "original_image_id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "applied_transformation": {
                "name": "ac5968d18a2d4c9dba68e2ed6d60acc9",
                "parameters": {
                    "args": ("3ef4ebf836fb4050934307b1d8cdea71",),
                    "kwargs": {"348d8e5f51af4087b9b0afc3837ac233": "39941d5462c64aedbbf587ec6b6961e0"},
                },
            },
        },
    ],
    "positional_texts": [],
    "tables": [],
    "order": [
        {"type": "image", "index": 0},
    ],
}

udata_dict_for_filtering = {
    "document_id": "94",
    "images": [
        {
            "id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "page": 77,
            "blob_name": "961f043ce7024ae9abfdfa3ede15c4fc",
            "width": 13,
            "height": 81,
        },
        {
            "id": "f4a57166bc764e47bebf5a3f2c81ab6d",
            "page": 77,
            "blob_name": "da9b5c0bb8804e07be2446d215bd7605",
            "width": 13,
            "height": 75,
            "original_image_id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
            "applied_transformation": {
                "name": "ac5968d18a2d4c9dba68e2ed6d60acc9",
                "parameters": {
                    "args": ("3ef4ebf836fb4050934307b1d8cdea71",),
                    "kwargs": {"348d8e5f51af4087b9b0afc3837ac233": "39941d5462c64aedbbf587ec6b6961e0"},
                },
            },
        },
    ],
    "positional_texts": [
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                    "bbox": {
                        "x": 0.5836914763426369,
                        "y": 0.028954713135527454,
                        "w": 0.21146973501109398,
                        "h": 0.01285531337381976,
                    },
                }
            ],
            "image_id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
        },
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                    "bbox": {
                        "x": 0.5836914763426369,
                        "y": 0.028954713135527454,
                        "w": 0.21146973501109398,
                        "h": 0.01285531337381976,
                    },
                }
            ],
            "image_id": "e63f7ccc006c4a57b20d824d241ec008",
        },
        {
            "id": "1ba521540a664eb9828165920ef27863",
            "page": 83,
            "wordboxes": [
                {
                    "word": {"content": "9e3bdffb645545f2bcc5f285e7f8d3e5", "confidence": 0.3768357036189134},
                    "bbox": {
                        "x": 0.5836914763426369,
                        "y": 0.028954713135527454,
                        "w": 0.21146973501109398,
                        "h": 0.01285531337381976,
                    },
                }
            ],
            "image_id": "5561c7cd3fe14cd8a32f88bc7d5d5817",
        },
    ],
    "tables": [
        {
            "id": "1bec586c7546457baa7ef244ef36eb1e",
            "page": 85,
            "max_column": 12,
            "max_row": 123,
            "coordinates": {
                "x": 0.5836914763426369,
                "y": 0.028954713135527454,
                "w": 0.21146973501109398,
                "h": 0.01285531337381976,
            },
            "name": "1c5e2e04ec8d44889db2374a605f72ab",
        }
    ],
    "order": [
        {"type": "table", "index": 0},
        {"type": "positional_text", "index": 0},
        {"type": "positional_text", "index": 1},
        {"type": "positional_text", "index": 2},
        {"type": "image", "index": 0},
        {"type": "image", "index": 1},
    ],
}

full_udata = UnifiedDataMapper.from_dict(full_udata_dict)
udata_with_image = UnifiedDataMapper.from_dict(udata_dict_with_image)
udata_for_filtering = UnifiedDataMapper.from_dict(udata_dict_for_filtering)
