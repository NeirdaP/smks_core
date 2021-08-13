"""actor.py."""
import sys
import logging
import pymel.core as pm
from ..utils.maya import decorators
from ..utils.maya import display
from ..pipe import kabaret_tools as kbt
from . import lib
from . import create
from . import rig_tools
from . import naming
from smks_core.rigging import attributes
from smks_core.pipe import attributes as pipe_attributes

SPACE = ' ' * 4

DEFAULT_NAMING_CONVENTION = naming.DEFAULT_NAMING_CONVENTION


@decorators.undoable
def actorize(
        items, size=-1,
        add_fly=False,
        add_msh_grp=True,
        add_root_grp=False,
        add_bksn=True,
        add_vray_attr=True,
        add_anim_grp=True,
        raise_error=False,
        naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create a position and traj anim controllers from selected items."""
    # position = None
    anims = []
    nulls = []

    anim_grp_name = 'anim_grp'

    # this value should be 3, for x, y, z
    vector_length = 3

    # default size
    if size <= 0:
        logging.info('{}Detecting size...'.format(SPACE))
        bbox = pm.exactWorldBoundingBox(items)
        logging.info('{}bbox: {}'.format(SPACE * 2, bbox))

        sizes = [
            extreme[1] - extreme[0]
            for extreme in [
                bbox[axis_index:len(bbox):vector_length]
                for axis_index in range(vector_length)]]
        logging.info('{}sizes: {}'.format(SPACE * 2, sizes))
        if sys.float_info.min < abs(size) < sys.float_info.max:
            logging.info(
                '{}Using the greatest of xyz dimensions as size'.format(SPACE))
            size = max(sizes)

    logging.info('size: {}'.format(size))
    controllers_dict = {
        'root_controller': {'color': 'green'},
        'root_sub_controller': {'shape': 'Arrow4'},
        'fly': {'shape': 'Fly'},
    }
    settings = ['root_controller', 'root_sub_controller']
    if add_fly:
        settings.append('fly')

    # Define root_grp ---------------------------------------------------------
    root_grp = None
    if add_root_grp:
        root_grp = pm.createNode(
            'transform', name=naming_convention.get_name(
                core_name='root_grp', item_type='group', side=None))
    # -------------------------------------------------------------------------

    # Define anim_grp ---------------------------------------------------------
    anim_grp = None
    if add_anim_grp:
        if not pm.objExists(anim_grp_name):
            # Create anim_grp
            anim_grp = pm.createNode('transform', name=anim_grp_name)
        else:
            anim_grp = pm.PyNode(anim_grp_name)
        if root_grp:
            pm.parent(anim_grp, root_grp)
    # -------------------------------------------------------------------------

    for core_name in settings:
        ctrl_dict = controllers_dict.get(core_name)
        shape_preset = ctrl_dict.get('shape', 'Square')
        color = ctrl_dict.get('color', 'yellow')
        # name = '_'.join(['c', part, 'anim'])
        anim = create.create_item(
            shape_type='nurbsCurve',
            shape_preset=shape_preset,
            shape_direction=tuple(lib.ACTOR_DIRECTION),
            scale=(size,) * 3,
            name=naming_convention.get_name(
                core_name=core_name, item_type='controller',
                side='middle',
            ))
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
                if root_grp:
                    pm.parent(anim, root_grp)

        # Set anims color
        anims.append(anim)

    root_controller = anims[0]
    logging.info("root_controller '{}' created.".format(root_controller))

    attributes.add_scale_attributes(root_controller)

    root_sub_controller = anims[1]
    logging.info("root_sub_controller '{}' created.".format(
        root_sub_controller))

    fly = None
    if len(anims) > 2:
        fly = anims[2]
        logging.info("Optionnal Fly controller '{}' created.".format(fly))

    # Create msh_grp if neededas
    asset_name = None
    if add_bksn or add_vray_attr:
        # asset_name = path_tools.get_scene_info('asset')
        asset = kbt.get_asset()
        asset_name = kbt.get_asset_name(asset)
        logging.debug('{}asset_name: {}'.format(SPACE * 2, asset_name))
        if not asset_name and raise_error:
            raise NameError('Unable to get asset name from scene title.')

    if add_msh_grp:
        msh_grp_name = 'msh_grp'
        if not pm.objExists(msh_grp_name):
            msh_grp = pm.createNode('transform', name='msh_grp')
        else:
            msh_grp = pm.PyNode(msh_grp_name)

        for item in items:
            if pm.lockNode(item, query=True)[0]:
                pm.lockNode(item, lock=False)

        for item in items:
            if item != msh_grp.name():
                pm.parent(item, msh_grp)
        pm.parent(msh_grp, anims[-1])

        logging.debug('{}Adding vray_attrs...'.format(SPACE))

        if add_vray_attr:
            # asset_type = path_tools.get_scene_info('asset_type')
            asset_type_name = kbt.get_asset_type_name(asset)
            logging.debug('{}asset_type_name: {}'.format(
                SPACE * 2, asset_type_name))
            pipe_attributes.update_vray_attr(
                msh_grp, asset_name=asset_name, asset_type=asset_type_name)

        if add_bksn:
            pm.sets(msh_grp, name='{}_BKSN'.format(asset_name))
    else:
        pm.parent(items, anims[-1])
        pm.sets(items, name='{}_BKSN'.format(asset_name))

    logging.debug('{}Detecting asset from scene...'.format(SPACE))

    return anims


def actorize_selection():
    """Create Position and traj controllers."""
    return actorize(pm.ls(sl=True))
