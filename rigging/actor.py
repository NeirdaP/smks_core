"""actor.py."""
import sys
import pymel.core as pm

from smks_core.logging import LOGGER, SPACE
from smks_core.utils.maya import decorators
from smks_core.utils.maya import display
from smks_core.utils.maya import pymel_tools
from smks_core.rigging import attributes
from smks_core.rigging import create
from smks_core.rigging import exceptions
from smks_core.rigging import ACTOR_DIRECTION, DEFAULT_SIZE
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging import rig_tools
# try:
#     from smks_core.pipe import kabaret_tools as kbt
# except Exception:
#     LOGGER.warning('kabaret_tools could not be imported.')


DEFAULT_SHAPE = 'Square'
DEFAULT_COLOR = 'yellow'
CONTROLLERS_DICT = {
    DEFAULT_NAMING_CONVENTION.get_first_controller_name(): {'color': 'green'},
    DEFAULT_NAMING_CONVENTION.get_second_controller_name(): {'shape': 'Arrow4'},
    DEFAULT_NAMING_CONVENTION.get_third_controller_name(): {'shape': 'Fly'},
}


def get_size_from_items(items):
    """
    :param items: list of maya items
    :return: size (float)
    """

    if not items:
        raise exceptions.InputError(
            'Expected an items list with at least one item to get size from, '
            'got \'{}\''.format(items))

    # this value should be 3, for x, y, z
    vector_length = 3

    LOGGER.info('{}Detecting size...'.format(SPACE))
    bbox = pm.exactWorldBoundingBox(items)
    LOGGER.info('{}bbox: {}'.format(SPACE * 2, bbox))

    # raise RuntimeError('tmp')

    sizes = [
        extreme[1] - extreme[0]
        for extreme in [
            bbox[axis_index:len(bbox):vector_length]
            for axis_index in range(vector_length)]]
    LOGGER.info('{}sizes: {}'.format(SPACE * 2, sizes))
    LOGGER.info('{}Using the greatest of xyz dimensions as size'.format(
        SPACE))
    size = max(sizes)

    if not sys.float_info.min < abs(size) < sys.float_info.max:
        raise ValueError('abs(size) is out of valid range'.format(abs(size)))

    LOGGER.info('size: {}'.format(size))
    return size


def get_grp(
        core_name, parent=None, naming_convention=DEFAULT_NAMING_CONVENTION):
    grp_name = naming_convention.get_name(core_name, 'group')
    LOGGER.info('Looking for grp named: {}...'.format(grp_name))
    if pm.objExists(grp_name):
        LOGGER.info('{}Exists!'.format(SPACE))
        homonyms = pm.ls(grp_name)
        LOGGER.info('{}Found {}.'.format(SPACE * 2, len(homonyms)))
        if len(homonyms) > 1:
            raise NameError('More than one item is named {}'.format(grp_name))
        grp = pymel_tools.get_pymel_item(grp_name)
        if parent != grp.getParent():
            LOGGER.warning('{}Reparenting \'{}\' to \'{}\''.format(
                SPACE * 2, grp, parent))
            pm.parent(grp, parent)
        return grp
    else:
        # Create anim_grp
        # return create.create_node(
        #     core_name, 'group', parent=parent,
        #     naming_convention=naming_convention)
        return create.group(
            core_name=core_name, parent=parent,
            naming_convention=naming_convention)


@decorators.undoable
def actorize(
        items,
        size=-1,
        asset=None,
        add_fly=False,
        add_msh_grp=True,
        add_setup_root_grp=False,
        add_bksn=True,
        add_vray_attr=True,
        add_anim_grp=True,
        raise_error=False,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create a position and traj anim controllers from selected items."""
    LOGGER.info('items: {}'.format(items))
    LOGGER.info('size: {}'.format(size))
    LOGGER.info('asset: {}'.format(asset))
    LOGGER.info('add_fly: {}'.format(add_fly))
    LOGGER.info('add_msh_grp: {}'.format(add_msh_grp))
    LOGGER.info('add_setup_root_grp: {}'.format(add_setup_root_grp))
    LOGGER.info('add_bksn: {}'.format(add_bksn))
    LOGGER.info('add_vray_attr: {}'.format(add_vray_attr))
    LOGGER.info('add_anim_grp: {}'.format(add_anim_grp))
    LOGGER.info('raise_error: {}'.format(raise_error))
    LOGGER.info('naming_convention: {}'.format(naming_convention))

    # if size is set to -1 (Auto) or 0, define appropriate size
    if size <= 0:
        if items:
            # from items if some are provided
            size = get_size_from_items(items)
        else:
            # from default size
            size = DEFAULT_SIZE

    settings = [
        naming_convention.get_first_controller_name(),
        naming_convention.get_second_controller_name()
    ]
    if add_fly:
        settings.append(naming_convention.get_third_controller_name())

    # Define root_grp ---------------------------------------------------------
    setup_root_grp = None
    if add_setup_root_grp:
        setup_root_grp = get_grp(
            'rig_root', naming_convention=naming_convention)
        # setup_root_grp = naming_convention.get_root_name()
        LOGGER.info('setup_root_grp: {}'.format(setup_root_grp))
    # -------------------------------------------------------------------------

    # Define anim_grp ---------------------------------------------------------
    anim_grp = None
    if add_anim_grp:
        anim_grp = get_grp('anim', naming_convention=naming_convention)
        LOGGER.info('anim_grp: {}'.format(anim_grp))

        if setup_root_grp:
            LOGGER.info('parenting anim_grp ({}) to setup_root_grp ({})'.format(
                anim_grp, setup_root_grp))
            pm.parent(anim_grp, setup_root_grp)
    # -------------------------------------------------------------------------

    anims = []
    nulls = []
    for core_name in settings:
        ctrl_dict = CONTROLLERS_DICT.get(core_name)
        shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

        anim = create.controller(
            core_name=core_name,
            naming_convention=naming_convention,
            side='center',
            scale=(size, ) * 3,
            shape_direction=tuple(ACTOR_DIRECTION),
            shape_preset=shape_preset
        )

        # Set controller color
        color = ctrl_dict.get('color', DEFAULT_COLOR)
        display.set_color(anim, color)

        anim = pm.PyNode(anim)
        if anims:
            pm.parent(anim, anims[-1])
            null = rig_tools.add_null(
                anim, naming_convention=naming_convention)
            nulls.append(null)
        else:
            if anim_grp:
                pm.parent(anim, anim_grp)
            else:
                if setup_root_grp:
                    pm.parent(anim, setup_root_grp)

        # Set anims color
        anims.append(anim)

    root_controller = anims[0]
    LOGGER.info("root_controller '{}' created.".format(root_controller))

    attributes.add_scale_attributes(root_controller)

    root_sub_controller = anims[1]
    LOGGER.info("root_sub_controller '{}' created.".format(
        root_sub_controller))

    fly = None
    if len(anims) > 2:
        fly = anims[2]
        LOGGER.info("Optional Fly controller '{}' created.".format(fly))

    asset_name = None
    if add_bksn or add_vray_attr:
        from smks_core.pipe.kabaret_tools import get_asset_name
        LOGGER.debug('{}Detecting asset from scene...'.format(SPACE))
        if asset is None:
            try:
                from smks_core.pipe.kabaret_tools import get_asset
                asset = get_asset()
                asset_name = get_asset_name(asset)
                LOGGER.debug('{}asset_name: {}'.format(SPACE * 2, asset_name))
                if not asset_name and raise_error:
                    raise NameError('Unable to get asset name from scene.')
            except Exception as e:
                asset = None
                LOGGER.warning(str(e))

    # Create msh_grp if needed
    if add_msh_grp:
        msh_grp = get_grp('msh', naming_convention=naming_convention)

        for item in items:
            if pm.lockNode(item, query=True)[0]:
                pm.lockNode(item, lock=False)

        for item in items:
            if item != msh_grp.name():
                pm.parent(item, msh_grp)
        pm.parent(msh_grp, anims[-1])

        if add_vray_attr:
            LOGGER.debug('{}Adding vray_attrs...'.format(SPACE))
            try:
                from smks_core.pipe.kabaret_tools import update_vray_attr
                from smks_core.pipe.kabaret_tools import get_asset_type_name
                asset_type_name = get_asset_type_name(asset)
                LOGGER.debug('{}asset_type_name: {}'.format(
                    SPACE * 2, asset_type_name))
                update_vray_attr(msh_grp, asset)
            except Exception as e:
                from smks_core.pipe.kabaret_tools import KabaretFlowError
                message = 'Unable to update vray_attr because: {}'.format(
                    str(e))
                if raise_error:
                    # raise e
                    raise KabaretFlowError(str(e))
                else:
                    LOGGER.warning(message)

        if add_bksn:
            from smks_core.pipe.kabaret_tools import get_bksn_name
            from smks_core.pipe.kabaret_tools import get_asset
            if asset:
                bksn_name = get_bksn_name(asset)
                if pm.objExists(bksn_name):
                    pm.sets(bksn_name, edit=True, addElement=msh_grp)
                else:
                    pm.sets(msh_grp, name=bksn_name)
    else:
        pm.parent(items, anims[-1])
        if asset_name:
            pm.sets(items, name='{}_BKSN'.format(asset_name))

    return anims


def actorize_selection():
    """Create Position and traj controllers."""
    return actorize(pm.ls(sl=True))
