"""
Module: api.hook_scripts

This module focuses on interacting with asset data in a pipeline or asset
management system.
It includes functions to retrieve information about assets, such as their names,
rigging, and associated tags.

Features:
- Asset retrieval: Functions to get specific kabaret asset instances.
- Asset information: Utilities to retrieve asset details, including name, type,
and tags.
- Pipeline integration: Designed for seamless integration with a production
pipeline, providing asset-related data extraction.
"""
from smks_core.api._services import _exported_names
from smks_core.src.pipe.kabaret.burrow.assets import (get_asset,
                                                      get_asset_name,
                                                      get_asset_type,
                                                      get_asset_type_name,
                                                      get_asset_tags)


__all__ = _exported_names(
        get_asset,
        get_asset_name,
        get_asset_type,
        get_asset_type_name,
        get_asset_tags)
