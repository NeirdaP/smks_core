# Pymel
import pymel.core as pm

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.naming.utils import get_item_short_name

# Local Relative Imports
from .utils import build_curve_from_script, add_nurbs_shape_to_item


def set_transform_shape_data(transform, name: str, shape_dicts: list[dict]):
    ref_shape_item = build_curve_from_script(curve_script={name: shape_dicts},
                                             direction=(0, 0, 0), name=name,
                                             suffix='import#')
    for shape in ref_shape_item.getShapes():
        LOGGER.info(f'- shape (before add_shape_to_item): '
                    f'{shape}')
        LOGGER.info(f'shape.lineWidth.get(): '
                    f'{shape.lineWidth.get()}')
    add_nurbs_shape_to_item(transform, ref_shape_item, replace_shape=True,
                            scale=(1, 1, 1), smart_resize=False)

    LOGGER.debug(f"Deleting ref_shape_item '{ref_shape_item}'"
                 f"...")
    pm.delete(ref_shape_item)


def set_items_shape_data(items, shape_data_dict):
    found_shape_data = 0
    selection_str = None

    LOGGER.info(f'selection_str: {selection_str}')
    for item in items:
        name = get_item_short_name(item)
        LOGGER.info(f'Looking for name: {name} in selection_str...')
        if selection_str is None or name in selection_str:
            if name in shape_data_dict:
                shape_dicts = shape_data_dict.pop(name)
                if shape_dicts:
                    LOGGER.info(f'Found shape_dicts {shape_dicts} for name: '
                                f'{name}')
                    found_shape_data += 1
                    set_transform_shape_data(item, name, shape_dicts)
        else:
            LOGGER.info(f'Unable to find item: {item}')
    LOGGER.info(f'Found {found_shape_data}/{len(items)} shape data.')
