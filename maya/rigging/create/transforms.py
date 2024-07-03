from pymel import core as pm

from smks_core.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.maya.rigging.constants import (DEFAULT_SCALE, DEFAULT_AIM_AXIS,
                                              DEFAULT_CONTROLLER)
from smks_core.maya.rigging.create.abstract import dag_node
from smks_core.maya.rigging.create.config import DefaultNames
from smks_core.maya.rigging.elements import RigElements
from smks_core.maya.rigging.joints import set_joint_side
from smks_core.maya.xforms.constants import IDENTITY


def create_transform(core_name=DefaultNames.TRANSFORM, matrix=IDENTITY,
                     naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                     side=None, scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElements.TRANSFORM
    return dag_node(
        name=naming_convention.get_name(core_name=core_name,
                                        item_type=_rig_element, side=side),
        matrix=matrix,
        parent=parent,
        scale=scale,
        transform_type=RigElements.transform_type(_rig_element))


def create_group(core_name=DefaultNames.GROUP, matrix=IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION, extra_part='',
                 parent=None, side=None, scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    _rig_element = RigElements.GROUP
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=_rig_element, side=side,
                                      extra_part=extra_part)
    transform_type = RigElements.transform_type(_rig_element)
    return dag_node(name=name, matrix=matrix, parent=parent, scale=scale,
                    transform_type=transform_type)


def create_joint(core_name=DefaultNames.JOINT,
                 matrix=IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION,
                 rig_element=RigElements.JOINT,
                 parent=None,
                 shape_type=None,
                 side=None,
                 radius=1.0,
                 extra_part='',
                 scale=DEFAULT_SCALE,
                 shape_direction=DEFAULT_AIM_AXIS,
                 shape_preset=DEFAULT_CONTROLLER):
    """
    Return a new joint item with a suffix _skin
    """
    assert isinstance(side, str), f'Expected a side of type string, got: {side}'
    name = naming_convention.get_name(core_name=core_name, item_type=rig_element,
                                      extra_part=extra_part, side=side)
    transform_type = RigElements.transform_type(rig_element)
    new_joint = dag_node(name=name, parent=parent, shape_type=shape_type,
                         matrix=matrix, scale=scale,
                         shape_direction=shape_direction,
                         shape_preset=shape_preset,
                         transform_type=transform_type)
    pm.makeIdentity(new_joint, t=False, r=True, s=False, apply=True)
    value = new_joint.r.get()
    assert tuple(value) == (0, 0, 0), (f'Expected {new_joint}.r of: 0, 0, 0, '
                                f'got: {value}.')
    new_joint.radius.set(radius)
    set_joint_side(new_joint, side)
    return new_joint


def create_skin_joint(*args, **kwargs):
    kwargs['rig_element'] = RigElements.SKIN_JOINT
    return create_joint(*args, **kwargs)


def create_base_joint(*args, **kwargs):
    kwargs['rig_element'] = RigElements.BASE_JOINT
    return create_joint(*args, **kwargs)


def create_fk_joint(*args, **kwargs):
    kwargs['rig_element'] = RigElements.FK_JOINT
    return create_joint(*args, **kwargs)


def create_ik_joint(*args, **kwargs):
    kwargs['rig_element'] = RigElements.IK_JOINT
    return create_joint(*args, **kwargs)
