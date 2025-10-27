# Standard Libraries
from typing import List

# Maya
from maya import cmds
from pymel.core.nodetypes import Transform, Joint

# Core - Logging
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.naming_conventions.maya_naming_convention import (
    MayaNamingConvention)

# Core - Maya - Nodes
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.connections import (
    get_connected_make_nurb_sphere_nodes)
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.nodes.create import (dag_node,
                                             create_axes_locator_shape,
                                             check_name_is_dry)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import (
    ShapePreset)
from smks_core.src.maya.nodes.xforms.constants import (MAYA_IDENTITY,
                                                       DEFAULT_SCALE)
from smks_core.src.maya.nodes.xforms.joints.constants import MIN_RADIUS

# Core - Maya - Rigging
from smks_core.src.maya.rigging.constants import (DEFAULT_AIM_AXIS,
                                                  DEFAULT_GUIDE_RADIUS)


def _create_guide_transform(
        core_name='new_guide_node#',
        rig_dag_type: RigDagType=RigDagType.EYE_GUIDE,
        matrix: List[float]=MAYA_IDENTITY,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale=DEFAULT_SCALE,
        shape_preset=ShapePreset.SPHERE,
        shape_direction=DEFAULT_AIM_AXIS,
        dry: bool = False) -> Transform | list[str]:
    names = []
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=RigDagType.GUIDE, side=side,
                                      extra_part=extra_part)
    check_name_is_dry(name)
    dag_node_result = dag_node(name=name,
                               rig_dag_type=rig_dag_type,
                               parent=parent,
                               matrix=matrix,
                               scale=scale,
                               shape_preset=shape_preset,
                               shape_direction=shape_direction,
                               dry=dry)
    if dry:
        assert isinstance(dag_node_result, list)
        guide = dag_node_result[0]
    else:
        assert isinstance(dag_node_result, (Transform, Joint))
        guide = dag_node_result
        assert isinstance(guide, Transform)

    names.extend(create_axes_locator_shape(guide, dry=dry))

    LOGGER.info(f'{names=}')

    if not dry:
        # Create leader radius attribute
        radius_attr = add_attr(guide,
                               MayaAttributeType.DOUBLE,
                               'radius',
                               min_value=MIN_RADIUS,
                               dv=DEFAULT_GUIDE_RADIUS)

        radius_attr_str = str(radius_attr)
        # Connect new leader radius attribute in the shapes size attributes
        for _shape in guide.getShapes():
            LOGGER.info(f'_shape: {_shape}')
            mns = get_connected_make_nurb_sphere_nodes(_shape)
            LOGGER.info(f'mns: {mns}')
            if mns:
                for make_nurbs_sphere_node in mns:
                    cmds.connectAttr(radius_attr_str,
                                     f'{make_nurbs_sphere_node}.radius')
            else:
                LOGGER.info(f'_shape: {_shape} is not a NurbsSphere')

                for axis in [_.upper() for _ in 'xyz']:
                    scale_attribute = f'{_shape}.localScale{axis}'
                    if cmds.objExists(scale_attribute):
                        if cmds.getAttr(scale_attribute) > 0:
                            cmds.connectAttr(radius_attr_str,
                                             scale_attribute)
    if dry:
        guide_nodes = cmds.ls(names)
        assert not guide_nodes, (f'Expected no created nodes, got: '
                                 f'{guide_nodes}')
        return names
    else:
        return guide


def create_guide(core_name='new_guide_node#',
                 rig_dag_type: RigDagType=RigDagType.GUIDE,
                 matrix=MAYA_IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION,
                 parent=None,
                 side=None,
                 extra_part=None,
                 scale=DEFAULT_SCALE,
                 shape_direction=DEFAULT_AIM_AXIS,
                 dry: bool=False):
    return _create_guide_transform(core_name=core_name,
                                   rig_dag_type=rig_dag_type,
                                   matrix=matrix,
                                   naming_convention=naming_convention,
                                   parent=parent,
                                   side=side,
                                   extra_part=extra_part,
                                   scale=scale,
                                   shape_direction=shape_direction,
                                   dry=dry)
