from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import Transform, Joint

from smks_core.src.maya.animation import ANIM_CURVE_TYPES
from smks_core.src.maya.animation.helpers import TARGET_ATTR, get_mirror_value
from smks_core.src.maya.core.nodes.dag.transforms.controllers_utils import \
    is_tagged_as_controller
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.attribute_types import StringAttr
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import \
    ShapePreset
from smks_core.src.pymel.core.nodes.attributes.utils import (
    get_incoming_connections, get_node_attrs)
from smks_core.src.pymel.core.nodes.attributes import add_model_attribute
from smks_core.src.pymel.core.utils import get_dimensions, create_controller
from smks_core.src.pymel.ui.utils import reset_items_attrs
from smks_core.src.smks_utils.logging import LOGGER


def add_world_space_leader(item):
    """
    Add a world space animated transform to parent given item
    Args:
        item:

    Returns:
        Newly created world space animated transform
    """
    size = max(get_dimensions([item, ]))
    # my_circle = pm.circle(radius=size, n=f'{item}_world_space_anim')[0]
    scale = [size, ] * 3
    world_controller = create_controller(f'{item}_world_space_anim',
                                         shape_preset=ShapePreset.AXES,
                                         scale=scale)
    # add_attr(world_controller, 'string', ln=TARGET_ATTR, dv=item)
    add_model_attribute(str(world_controller),
                        StringAttr(TARGET_ATTR, dv=item))

    keyframes = pm.keyframe(item, query=True, timeChange=True)
    if not keyframes:
        matrix = pm.xform(item, q=True, ws=True, matrix=True)
        pm.xform(world_controller, ws=True, matrix=matrix)
    else:
        original_frame = pm.currentTime(query=True)
        for frame in keyframes:
            pm.currentTime(frame)
            pm.refresh()
            matrix = pm.xform(item, q=True, ws=True, matrix=True)
            pm.xform(world_controller, ws=True, matrix=matrix)

            for transform in 'trs':
                for axis in 'xyz':
                    pm.setKeyframe(world_controller,
                                   attribute=f'{transform}{axis}')
        pm.currentTime(original_frame)
    pm.parentConstraint(world_controller, item, mo=False)


def mirror_item_attrs(item: Transform,
                      attr_exceptions: list[str]=(),
                      type_exceptions: list[str]=('string',)):
    """
    Mirror item attributes' value for animation mirror pose
    Args:
        item: Item to mirror
        attr_exceptions: attribute name exceptions
        type_exceptions: attribute type exceptions

    Returns:

    """
    kwargs = {'short_names': True, 'unlocked': True}

    all_attrs = get_node_attrs(item, **kwargs)

    # List user attributes
    user_attributes = pm.listAttr(item, k=True, ud=True)

    mirrored = []
    skipped = []
    for i, attr in enumerate(all_attrs):
        try:
            full_attr = pm.PyNode(f'{item}.{attr}')
            if full_attr.type() in type_exceptions:
                raise TypeError(f'{attr} is of a type_exception '
                                f'({full_attr.type()}).')
            # check if attr is in attr_exceptions
            elif attr in attr_exceptions:
                raise AttributeError(f'{attr} is an attr_exception.')
            else:
                # get mirror value
                mirror_value = get_mirror_value(full_attr)

                for flag in ('lock',):
                    info = pm.getAttr(full_attr, **{flag: True})
                    if pm.getAttr(full_attr, **{flag: True}):
                        raise RuntimeError(f'{attr} is locked.')

                # connections = pm.listConnections(full_attr)
                connections = get_incoming_connections(full_attr)
                if connections:
                    for source_plug, dest_plug in connections:
                        source_type = source_plug.node().type()
                        if source_type not in ANIM_CURVE_TYPES:
                            raise RuntimeError(f'{attr} is connected to a node '
                                               f'of type {source_type}. Only '
                                               f'Animation Curve connections '
                                               f'are allowed.')

            LOGGER.info(f'Applying mirror value: {mirror_value} to attribute '
                        f'{full_attr}.')
            full_attr.set(mirror_value)
            pm.setKeyframe(item, attribute=attr, t=[pm.currentTime(), ] * 2)
            mirrored.append(attr)
        except Exception as e:
            LOGGER.warning(f"Skipping attr {attr} because: {e}")
            skipped.append(attr)


@undoable
def mirror_items_attrs(items, attr_exceptions=()):
    if not items:
        return 0
    items_amount = len(items)
    amount = 0

    for i, item in enumerate(items):
        if mirror_item_attrs(item, attr_exceptions=attr_exceptions):
            amount += 1
    message = '{}mirrored {}/{} item{}.'.format(
        'Successfully ' * (amount > 0),
        amount, items_amount, 's' * (items_amount > 1))
    LOGGER.info(message)
    return amount


def reset_selected():
    reset_items_attrs(cmds.ls(sl=True, type='transform'))


def get_parent_anim(parent: Transform | Joint) -> Transform | Joint | None:
    """
    Args:
        parent:

    Returns:
        Given parent, is tagged as a controller, or None
    """
    if not is_tagged_as_controller(str(parent)):
        return None
    return parent
