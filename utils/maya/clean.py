import os
from smks_core.utils.python import logging_tools
import pymel.core as pm
from . import create_items, decorators, files, shaders as shader_tools, scene
from . import lib as maya_lib
from smks_core.utils.python import time_tools
from smks_core.pipe import lib

LOGGER = logging_tools.get_smks_core_logger()
SPACE = ' ' * 4
DEFAULT_MAYA_SHAPE_SUFFIX = maya_lib.DEFAULT_MAYA_SHAPE_SUFFIX


def _check_imported_nodes(imported_nodes):
    if not imported_nodes:
        raise RuntimeError('Nothing was imported')
    for _ in imported_nodes:
        LOGGER.info('{}- {}'.format(SPACE, _))
    if len(imported_nodes) > 2:
        raise RuntimeError('More than 2 nodes have been imported')


def export_item(item, backup_grp_name=lib.CLEAN_BACKUP_GRP):
    # parents = pm.listRelatives(item, parent=True)
    # parent = parents[0] if parents else None
    item_nice = str(item.name()).replace('|', '_')
    item_short = str(item.shortName())

    # Export item into an obj file
    pm.select(item, r=True)
    exported_obj_file = files.export_obj(
        os.path.join(lib.OBJ_EXPORT_PATH, '{}.obj'.format(item_nice)))
    LOGGER.info('exported_obj_file: {}'.format(exported_obj_file))
    imported_nodes = files.import_file(exported_obj_file)

    _check_imported_nodes(imported_nodes)

    clean_item = pm.PyNode(imported_nodes[0])
    LOGGER.info('clean_item: {}'.format(clean_item))

    # Rename
    pm.rename(item, '_'.join([item_nice, time_tools.get_timestamp()]))
    pm.rename(clean_item, item_short)

    # Re parent _clean_item like original item was
    if item.getParent():
        pm.parent(clean_item, item.getParent())

    if backup_grp_name:
        if not pm.objExists(backup_grp_name):
            backup_grp = create_items.create_system_grp(backup_grp_name)
        else:
            backup_grp = pm.PyNode(backup_grp_name)
        pm.parent(item, backup_grp)
        backup_grp.v.set(False)

    if clean_item.shortName() != item_short:
        raise RuntimeError(
            'clean_item "{}" does not have expected short name "{}"'
            .format(clean_item.shortName(), item_short))

    LOGGER.info(
        'Cleaned item: "{}" and backup the original item as "{}"'.format(
            clean_item, item))
    return clean_item


@decorators.undoable
def clean_item(
        item,
        obj_export=True,
        # backup_suffix='clean_backup',
        backup_grp_name=lib.CLEAN_BACKUP_GRP):
    """
    Clean given item by exporting it as an obj file, re-importing it and
    re-applying its shaders.
    """
    pm.makeIdentity(item, apply=True, t=True, r=True, s=True, n=False, pn=True)
    pm.delete(item, ch=True)

    items = pm.ls(item.name(), long=False)
    if not items:
        raise RuntimeError(
            'No item nammed "{}" exists in the scene.'.format(item))
    if len(items) > 1:
        raise RuntimeError(
            'More than 1 item is nammed "{}" in the scene.'.format(item))

    # get shader
    LOGGER.info('Getting assigned shaders...')
    assigned_shaders = []
    for shape in item.getShapes():
        shaders = shader_tools.get_assigned_shaders(shape)
        if shaders:
            assigned_shaders.extend(shaders)
    LOGGER.info('assigned_shaders: {}'.format(assigned_shaders))

    assigned_shaders = list(set(assigned_shaders))

    assigned_shader = None
    if assigned_shaders:
        if len(assigned_shaders) > 1:
            raise RuntimeError(
                'More than one ({}) shaders are connected to item : {}'
                .format(len(assigned_shaders), item))
        assigned_shader = assigned_shaders[0]
    LOGGER.info('assigned_shader: {}'.format(assigned_shader))
    # Store item_nice name, getting rid of Maya invalid caracters
    # clean_item = item
    if obj_export:
        export_item(item, backup_grp_name)

    if assigned_shader:
        shader_tools.assign_shader(
            [item],
            assigned_shader.type(), assigned_shader.name(), use_existing=True)


def clean_items(items):
    if not items:
        raise RuntimeError('No items to clean were provided.')
    cleaned = [clean_item(_) for _ in items]
    if not cleaned:
        raise RuntimeError(
            'None of the {} provided items could be cleaned.'.format(
                len(items)))
    message = 'Succesfuly cleaned {}/{} items.'.format(
        len(cleaned), len(items))
    LOGGER.info(message)
    return message


def clean_shape_names(shape_suffix=DEFAULT_MAYA_SHAPE_SUFFIX):
    items = pm.ls(type='transform')
    multiple_shaped_items = scene.get_multiple_shaped_items(items)
    if multiple_shaped_items:
        raise RuntimeError('{} items have multiple shapes'.format(
            len(multiple_shaped_items)))

    for item in items:
        for shape in item.getShapes():
            new_shape_name = '{}{}'.format(str(item), shape_suffix)
            LOGGER.info('{}Renaming {} into {}...'.format(
                SPACE, str(shape), new_shape_name))
            try:
                pm.rename(shape, new_shape_name)
            except Exception as e:
                print e
