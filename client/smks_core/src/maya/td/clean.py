# Standard Libraries
import os

# Pymel
import pymel.core as pm

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import get_timestamp

# Core - Pipe
from smks_core.src.pipe.constants import CLEAN_BACKUP_GRP
from smks_core.src.pipe.api import retrieve_obj_export_temp_directory

# Core - Maya
from smks_core.src.maya.create_items import create_system_grp
from smks_core.src.maya.core.file_utils import import_file, export_obj
from smks_core.src.maya.core.nodes.dag.shapes.constants import (
    DEFAULT_MAYA_SHAPE_SUFFIX)
from smks_core.src.pymel.core.nodes.utils import get_multiple_shaped_items


def _check_imported_nodes(imported_nodes):
    if not imported_nodes:
        raise RuntimeError('Nothing was imported')
    if len(imported_nodes) > 2:
        raise RuntimeError('More than 2 nodes have been imported')


def export_item(item, backup_grp_name=CLEAN_BACKUP_GRP):
    # parents = pm.listRelatives(item, parent=True)
    # parent = parents[0] if parents else None
    item_nice = str(item.name()).replace('|', '_')
    item_short = str(item.shortName())

    # Export item into an obj file
    pm.select(item, r=True)
    exported_obj_file = export_obj(os.path.join(retrieve_obj_export_temp_directory(),
                                                f'{item_nice}.obj'))
    imported_nodes = import_file(exported_obj_file)

    _check_imported_nodes(imported_nodes)

    clean_item = pm.PyNode(imported_nodes[0])

    # Rename
    pm.rename(item, '_'.join([item_nice, get_timestamp()]))
    pm.rename(clean_item, item_short)

    # Re parent _clean_item like original item was
    if item.getParent():
        pm.parent(clean_item, item.getParent())

    if backup_grp_name:
        if not pm.objExists(backup_grp_name):
            backup_grp = create_system_grp(backup_grp_name)
        else:
            backup_grp = pm.PyNode(backup_grp_name)
        pm.parent(item, backup_grp)
        backup_grp.v.set(False)

    if clean_item.shortName() != item_short:
        raise RuntimeError(f'clean_item "{clean_item.shortName()}" does not '
                           f'have expected short name "{item_short}"')

    LOGGER.info(f'Cleaned item: "{clean_item}" and backup the original item '
                f'as "{item}"')
    return clean_item


def clean_shape_names(shape_suffix=DEFAULT_MAYA_SHAPE_SUFFIX):
    items = pm.ls(type='transform')
    multiple_shaped_items = get_multiple_shaped_items(items)
    if multiple_shaped_items:
        raise RuntimeError(f'{len(multiple_shaped_items)} items have multiple '
                           f'shapes.')

    for item in items:
        for shape in item.getShapes():
            new_shape_name = f'{str(item)}{shape_suffix}'
            try:
                pm.rename(shape, new_shape_name)
            except Exception as e:
                print(e)
