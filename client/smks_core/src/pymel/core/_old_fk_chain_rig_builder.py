from pymel import core as pm

from smks_core.src.maya.core.nodes.dag.hierarchy import add_nulls
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.rigging.constants import DEFAULT_AIM_AXIS

# Local Relative Imports
from .nodes.attributes.utils import add_attr
from .utils import update_with_nurbs


def rig_fk_chain(leader=None, anims=tuple(), shape_direction=DEFAULT_AIM_AXIS,
                 shape_preset=ShapePreset.SPHERE):
    """
    Grants similar results as Pymonk FkChainRigBuilder starting from an
    already existing rigged fk chain.
    The last controller is used as the leader and drives the rotations and
    scales of all the parent fk controllers in the chain through an extra
    connected null that is added between the controller and its original
    parent null.
    A custom attribute is also added to display or hide the parent
    controllers' shapes.
    Args:
        leader: animation controller meant to drive the other anims' rotations.
        anims: animation controllers meant to be driven by leader's rotations.
        shape_direction: main axis of the fk chain (default is Y, (0, 1, 0)).
        shape_preset: name of the shape preset (default is 'Sphere').
    """
    if not leader and not anims:
        selected_items = pm.ls(sl=True, type='transform')
        leader = selected_items[-1]
        anims = selected_items[:-1]
    assert leader, (f'Expected a leader anim controller, got: {leader} of type '
                    f'{type(leader)}.')
    assert anims, (f'Expected anims controllers, got: {anims} of type '
                    f'{type(anims)}.')
    offset_visibility_attr = add_attr(leader, 'bool', ln='offset_visibility')
    results = update_with_nurbs((leader,),  replace=True,
                                shape_direction=shape_direction,
                                shape_preset=shape_preset)

    for anim in anims:
        shapes = anim.getShapes()
        for shape in shapes:
            pm.connectAttr(offset_visibility_attr, shape.v)
    connected_nulls = add_nulls(anims, extra_part='connected')
    for null in connected_nulls:
        pm.connectAttr(leader.r, null.r)
        pm.connectAttr(leader.s, null.s)
