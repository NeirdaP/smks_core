from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.references.cmds import import_references
from smks_core.src.pipe.kabaret import get_bksn_name


def rename_destination_items(items, source_asset, destination_asset):
    items_amount = len(items)
    if items_amount:
        LOGGER.debug('renaming {} items...'.format(items_amount))
        for item in items:
            LOGGER.debug('{}- {}'.format(SPACE, item))


def check_destination_bksn(source_asset, destination_asset):
    source_bksn = '_'.join([source_asset, 'BKSN'])
    destination_bksn = '_'.join([destination_asset, 'BKSN'])

    if not maya.cmds.objExists(destination_bksn):
        if not maya.cmds.objExists(source_bksn):
            return False
        else:
            destination_bksn = maya.cmds.rename(source_bksn, destination_bksn)

    return True


def offshoot_asset():

    maya.cmds.undoInfo(openChunk=True)
    try:

        # Current Asset
        source_asset = ''

        # New Asset
        destination_asset = ''

        LOGGER.debug(f"Offshooting Destination Asset '{source_asset}' from "
                     f"Source Asset '{destination_asset}'")

        # Get items to rename (Optionnal)
        items_to_rename = []

        if items_to_rename:
            rename_destination_items(
                items_to_rename=items_to_rename,
                source_asset=source_asset,
                destination_asset=destination_asset)

        # Import needed mod references
        needed_references = get_needed_references(
                source_asset=source_asset,
                destination_asset=destination_asset)
        import_references(needed_references)

        # Remove unused references
        unused_references = get_unused_references(
            source_asset=source_asset,
            destination_asset=destination_asset)
        remove_references(unused_references)

        # Make sure that Destination Asset's BKSN exists
        destination_bksn = get_bksn_name(
            source_asset=source_asset,
            destination_asset=destination_asset)

        # Update VRayUserAttribute with Destination Asset's name
        destination_vray_user_attribute = None

    finally:
        maya.cmds.undoInfo(closeChunk=True)
    return True
