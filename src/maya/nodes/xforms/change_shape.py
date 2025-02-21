from typing import List

from smks_core.src.logging import LOGGER
import pymel.core as pm

from smks_core.src.maya.rigging.curve_tools import build_curve
from smks_core.src.maya.rigging.update_item_shape import add_nurbs_shape_to_item
from smks_core.src.python.object_types import check_type


def set_transform_shape_data(transform, name, shape_dicts):
    ref_shape_item = build_curve(curve_script={name: shape_dicts},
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


def set_items_shape_data(items, shape_data_dict, selection: List):
    found_shape_data = 0
    selection_str = None
    if selection:
        check_type(selection, list, 'selection')
        selection_str = [f'{_}' for _ in selection]
        # check_types(selection_str, str, 'selection_str')
    LOGGER.info(f'selection_str: {selection_str}')
    for item in items:
        name = item.nodeName()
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
            LOGGER.debug(f'Unable to find item: {item}')
    LOGGER.debug(f'Found {found_shape_data}/{len(items)} shape data.')
