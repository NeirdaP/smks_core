import os
import logging
import maya.cmds as mc
from . import create_items, decorators, files
from smks_core.utils.python import time_tools
from smks_core.pipe import lib


@decorators.undoable
def clean_item(
        item,
        obj_export=True,
        # backup_suffix='clean_backup',
        backup_grp=lib.CLEAN_BACKUP_GRP):
    mc.makeIdentity(item, apply=True, t=True, r=True, s=True, n=False, pn=True)
    mc.delete(item, ch=True)

    items = mc.ls(item, long=False)
    if not items:
        raise RuntimeError(
            'No item nammed "{}" exists in the scene.'.format(item))
    if len(items) > 1:
        raise RuntimeError(
            'More than 1 item is nammed "{}" in the scene.'.format(item))
    item = items[0]

    # Store item_nice name, getting rid of Maya invalid caracters
    item_nice = item.replace('|', '_')
    item_short = item.split('|')[-1]

    _clean_item = item
    if obj_export:
        parents = mc.listRelatives(item, parent=True)
        parent = parents[0] if parents else None

        # Export item into an obj file
        mc.select(item, r=True)
        exported_obj_file = files.export_obj(
            os.path.join(
                lib.OBJ_EXPORT_PATH, '{}.obj'.format(item_nice)))
        logging.info('exported_obj_file: {}'.format(exported_obj_file))
        imported_nodes = files.import_obj(exported_obj_file)

        if len(imported_nodes) > 2:
            raise RuntimeError('More than 2 nodes have been imported')

        imported_item = imported_nodes[0]
        logging.info('imported_item: {}'.format(imported_item))

        # Adding backup suffi to original item
        original_item = mc.rename(
            item, '_'.join([item_nice, time_tools.get_timestamp()]))
        if backup_grp:
            original_item = mc.parent(
                original_item, create_items.create_system_grp(backup_grp))[0]
            mc.setAttr('{}.v'.format(backup_grp), False)

        # Rename _clean_item
        _clean_item = mc.rename(imported_item, item_short)

        # Re parent _clean_item like original item was
        if parent:
            _clean_item = mc.parent(_clean_item, parent)[0]

    if _clean_item != item:
        raise RuntimeError(
            '_clean_item "{}" does not have expected name "{}"'.format(
                _clean_item, item))

    logging.info(
        'Cleaned item: "{}" and backup the original item as "{}"'.format(
            _clean_item, original_item))


def clean_items(items):
    cleaned = [clean_item(_) for _ in items]
    message = 'Succesfuly cleaned {}/{} items.'.format(
        len(cleaned), len(items))
    logging.info(message)
    return message
