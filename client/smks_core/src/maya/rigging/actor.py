"""actor.py."""
import sys

import pymel.core as pm

from smks_core.src.exceptions import InputError

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.constants import DEFAULT_SIZE
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.xforms.pymel import create_group
from smks_core.src.maya.pymel.virtual_instances.get import get_pymel_item
from smks_core.src.maya.rigging.actor_config import (CONTROLLERS_DICT,
                                                     DEFAULT_SHAPE)
from smks_core.src.maya.rigging.attributes.add import add_scale_attributes
from smks_core.src.maya.rigging.constants import ACTOR_DIRECTION
from smks_core.src.maya.rigging.display import DEFAULT_COLOR

# from smks_core.src.maya import ACTOR_DIRECTION
# from smks_core.src.maya import DEFAULT_SIZE
# from smks_core.src.maya import (DEFAULT_SHAPE, DEFAULT_COLOR,
#                                 CONTROLLERS_DICT)
# from smks_core.src.maya.rigging.attributes.add import add_scale_attributes
# from smks_core.src.maya.nodes.create import create_controller
# from smks_core.src.maya.nodes.xforms.pymel import create_group
# from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.pipe.kabaret.burrow.assets import (get_bake_output_name,
                                                      get_asset,
                                                      get_asset_name)


def get_size_from_items(items):
    """
    :param items: list of maya items
    :return: size (float)
    """

    if not items:
        raise InputError('Expected an items list with at '
                                              'least one item to get size from,'
                                              ' got \'{}\''.format(items))
    # this value should be 3, for x, y, z
    vector_length = 3

    bbox = pm.exactWorldBoundingBox(items)
    size = max([extreme[1] - extreme[0]
                for extreme in [bbox[axis_index:len(bbox):vector_length]
                                for axis_index in range(vector_length)]])
    if not sys.float_info.min < abs(size) < sys.float_info.max:
        raise ValueError('abs(size) is out of valid range'.format(abs(size)))
    return size


def get_grp(core_name, parent=None,
            naming_convention=DEFAULT_NAMING_CONVENTION):
    grp_name = naming_convention.get_name(core_name, 'group')
    if pm.objExists(grp_name):
        homonyms = pm.ls(grp_name)
        if len(homonyms) > 1:
            raise NameError('More than one item is named {}'.format(grp_name))
        grp = get_pymel_item(grp_name)
        if parent != grp.getParent():
            LOGGER.warning(f'Reparenting \'{grp}\' to \'{parent}\'')
            pm.parent(grp, parent)
        return grp
    else:
        return create_group(core_name=core_name, parent=parent,
                            naming_convention=naming_convention)


def get_settings(add_fly, naming_convention):
    settings = [naming_convention.get_first_controller_name(),
                naming_convention.get_second_controller_name()]
    if add_fly:
        settings.append(naming_convention.get_third_controller_name())
    return settings


def add_to_bake_output_set(items, asset):
    set_name = get_bake_output_name(asset)
    if pm.objExists(set_name):
        pm.sets(set_name, edit=True, addElement=items)
    else:
        pm.sets(items, name=set_name)


@undoable
def actorize(items,
             size=-1,
             asset=None,
             add_fly=False,
             add_msh_grp=True,
             add_rig_root_grp=False,
             add_bake_output_set=True,
             add_anim_grp=True,
             raise_error=False,
             naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create a position and traj anim controllers from selected items."""
    items = list(map(pm.PyNode, items))

    # if size is set to -1 (Auto) or 0, define appropriate size
    if size <= 0:
        if items:
            # from items if some are provided
            size = get_size_from_items(items)
        else:
            # from default size
            size = DEFAULT_SIZE

    rig_root_grp = None
    if add_rig_root_grp:
        rig_root_grp = get_grp('rig_root',
                               naming_convention=naming_convention)

    anim_grp = None
    if add_anim_grp:
        anim_grp = get_grp('anim', parent=rig_root_grp,
                           naming_convention=naming_convention)

    anims = []
    nulls = []
    for core_name in get_settings(add_fly, naming_convention):
        ctrl_dict = CONTROLLERS_DICT.get(core_name)
        shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

        anim = create_controller(core_name=core_name,
                                 naming_convention=naming_convention,
                                 side='center', scale=(size,) * 3,
                                 shape_direction=tuple(ACTOR_DIRECTION),
                                 shape_preset=shape_preset)

        # Set controller color
        color = ctrl_dict.get('color', DEFAULT_COLOR)
        set_color(anim, color)

        anim = pm.PyNode(anim)
        if anims:
            pm.parent(anim, anims[-1])
            null = add_null(anim, naming_convention=naming_convention)
            nulls.append(null)
        else:
            if anim_grp:
                pm.parent(anim, anim_grp)
            else:
                if rig_root_grp:
                    pm.parent(anim, rig_root_grp)

        # Set anims color
        anims.append(anim)

    root_controller = anims[0]

    add_scale_attributes(root_controller)

    root_sub_controller = anims[1]

    fly = None
    if len(anims) > 2:
        fly = anims[2]

    asset_name = None
    if add_bake_output_set:
        if asset is None:
            try:
                # from smks_core.src import get_asset
                # from smks_core.src import get_asset_name
                asset = get_asset()
                asset_name = get_asset_name(asset)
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

        if add_bake_output_set:
            add_to_bake_output_set(msh_grp, asset)
    else:
        pm.parent(items, anims[-1])
        if add_bake_output_set and asset_name:
            add_to_bake_output_set(items, asset)

    return anims


def actorize_selection():
    """Create Position and traj controllers."""
    return actorize(pm.ls(sl=True))
