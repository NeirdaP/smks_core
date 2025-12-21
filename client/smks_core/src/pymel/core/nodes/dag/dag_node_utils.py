from maya import cmds
from pymel import core as pm
from pymel.core.nodetypes import (Transform, DagNode, Shape, Joint,
                                  MakeNurbSphere)

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type

# Maya - Core
from smks_core.src.maya.core.nodes.dag.utils import (validate_inputs,
                                                     validate_transform)
from smks_core.src.maya.core.enums import MayaSide
from smks_core.src.maya.core.maths_utils import check_matrix_is_valid
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.attributes.set.cmds import set_joint_radius
from smks_core.src.maya.core.nodes.dag.shapes.constants import (
    DEFAULT_LINE_WIDTH)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets.utils\
    import get_shape_dicts
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.validator_utils import (ensure_name_is_dry,
                                                           ensure_names_are_dry,
                                                           get_valid_transform_type,
                                                           get_valid_shape_type)
from smks_core.src.maya.core.nodes.xforms.utils import (
    check_joint_rotations_are_null, reset_xform)
from smks_core.src.maya.core.nodes.dag.constants import (MAYA_IDENTITY,
                                                         DEFAULT_SCALE,
                                                         DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                                                         TRANSFORM_TYPES)
from smks_core.src.maya.core.nodes.attributes.enums import RotateOrder
from smks_core.src.maya.core.nodes.transform_utils import (
    set_transform_rotate_order)
from smks_core.src.maya.naming_conventions import (DefaultNames,
                                                   MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)
from smks_core.src.maya.rigging.constants import (DEFAULT_CONTROLLER,
                                                  DEFAULT_AIM_AXIS)
from smks_core.src.maya.rigging.joints import set_joint_side

# Core - Pymel (safe to import low-level package)
from smks_core.src.pymel.core.virtual_instances.utils import get_pymel_item

# Local Relative Imports
from .xforms import PM_TRANSFORM_TYPES
from .shapes import create_curve_shape
from .xforms.joints import nodes_are_joints


def dag_node(name: str='new_item#',
             rig_dag_type: RigDagType=None,
             transform_type: MayaXform=None,
             shape_type: MayaShapeType=None,
             parent: Transform | str=None,
             matrix: list[float]=MAYA_IDENTITY,
             scale: Vector3=DEFAULT_SCALE,
             shape_preset: ShapePreset=DEFAULT_CONTROLLER,
             shape_direction: Vector3=DEFAULT_AIM_AXIS,
             always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
             line_width: float=-1,
             rotate_order: RotateOrder=RotateOrder.XYZ,
             inverse_scale: bool=True,
             dry: bool=False) -> DagNode | list[str]:
    # Check inputs ############################################################
    validate_inputs(rig_dag_type, transform_type, parent)
    transform_type = get_valid_transform_type(transform_type, rig_dag_type)
    shape_type = get_valid_shape_type(shape_type, rig_dag_type)

    # Create transform ####################################################
    transform = None
    if transform_type:

        if dry:
            transform = name
            shape_name = f'{name}Shape'
            ensure_names_are_dry([transform, shape_name], dry)
        else:
            transform = create_transform(transform_type,
                                         name=name,
                                         parent=parent,
                                         rotate_order=rotate_order,
                                         inverse_scale=inverse_scale)
        if matrix and not dry:
            check_matrix_is_valid(matrix)
            pm.xform(transform, ws=True, matrix=matrix)
    elif parent:
        if dry:
            check_type(parent, str, 'parent')
        else:
            transform = get_pymel_item(parent)
            if not isinstance(transform, PM_TRANSFORM_TYPES):
                raise TypeError(f'Expected a ref_transform of type '
                                f'{TRANSFORM_TYPES}, got {transform.type()})')
    else:
        raise RuntimeError('Unable to define transform')

    # Create Shapes #######################################################
    shapes = []
    if shape_type and transform:
        ensure_name_is_dry(f'{name}Shape', dry)
        shapes.extend(create_shape(shape_type,
                                   transform=transform,
                                   shape_preset=shape_preset,
                                   shape_direction=shape_direction,
                                   scale=scale,
                                   name=transform,
                                   always_on_top=always_on_top,
                                   line_width=line_width,
                                   dry=dry))
    if dry:
        transform_and_shapes = [transform, ] + shapes
        return transform_and_shapes
    else:
        return transform


def set_inverse_scale(transform: Transform | Joint, parent: Transform | Joint,
                      inverse_scale: bool):
    LOGGER.info(f'inverse_scale: {inverse_scale}')

    are_joints = nodes_are_joints([transform, parent])
    if inverse_scale and are_joints:
        try:
            pm.connectAttr(parent.scale, transform.inverseScale)
        except Exception as e:
            LOGGER.warning(str(e))

    if not inverse_scale and are_joints:
        connections = pm.listConnections(transform.inverseScale, s=True,
                                         d=False, p=True)
        LOGGER.info(f'{transform} inverseScale connections: {connections}')
        if connections:
            LOGGER.warning(f'{transform} has incoming inverseScale '
                           f'connections: {connections}')
            LOGGER.warning('Disconnecting them.')
            transform.inverseScale.disconnect()

        connections = pm.listConnections(transform.inverseScale, s=True,
                                         d=False, p=True)
        LOGGER.info(f'{transform} inverseScale connections: {connections}')


def create_transform(transform_type: MayaXform,
                     name: str=DefaultNames.TRANSFORM,
                     parent: Transform=None,
                     rotate_order: RotateOrder=RotateOrder.XYZ,
                     inverse_scale: bool=True):
    """Create a transform node with the given transform type and name. If
    both new_transform and parent are joints, automatically connect parent's
    scale into new_transform's inverseScale attribute."""
    transform = pm.createNode(transform_type.value, name=name, parent=parent)
    set_inverse_scale(transform, parent, inverse_scale)
    set_transform_rotate_order(f'{transform}', rotate_order)
    return transform


def create_shape(shape_type: MayaShapeType,
                 transform: Transform | str,
                 shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                 shape_direction: Vector3=DEFAULT_AIM_AXIS,
                 scale: Vector3=DEFAULT_SCALE,
                 name='new_shape#',
                 always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
                 line_width: float=DEFAULT_LINE_WIDTH,
                 dry: bool=False) -> list[Shape] | list[str]:

    if dry:
        ensure_name_is_dry(f'{name}Shape', dry)
    else:
        check_type(transform, Transform, 'transform')
        check_type(shape_type, MayaShapeType, 'shape_type')

    new_shape = None
    new_shapes = []

    if shape_type is MayaShapeType.NURBS_CURVE:
        if not shape_preset:
            raise ValueError(f"A shape preset is mandatory with '{shape_type}'"
                             f" shape type.")
        shape_dicts = get_shape_dicts(shape_preset)
        if not shape_dicts:
            raise NameError(f'No shape_dict were found from shape_preset name:'
                            f' {shape_preset}')
        for i, shape_dict in enumerate(shape_dicts):
            shapes = create_curve_shape(shape_dict=shape_dict,
                                        transform=f'{transform}',
                                        shape_direction=shape_direction,
                                        scale=scale,
                                        always_on_top=always_on_top,
                                        line_width=line_width,
                                        name=f'{name}_{i + 1}',
                                        dry=dry)
            if dry:
                new_shapes.append(shapes)
                maya_shapes = cmds.ls(new_shapes)
                assert not maya_shapes, (f'Expected no shape in dry mode, '
                                         f'got: {maya_shapes=}.')
            else:
                pymel_shapes = pm.ls(shapes, type=shape_type.value)
                assert pymel_shapes, (f'Expected pymel_shapes, '
                                      f'got: {pymel_shapes=}.')
                new_shapes.extend(pymel_shapes)

    else:
        shape_name = f'{name}Shape'
        if dry:
            ensure_name_is_dry(shape_name, dry)
            new_shapes.append(shape_name)
        else:
            new_shape = pm.createNode(shape_type.value, p=transform,
                                      name=shape_name)
            new_shapes.append(new_shape)

    if new_shape and shape_type is MayaShapeType.NURBS_SURFACE:

        make_nurbs_sphere_node = create_surface_shape(
                shape=new_shape, shape_preset=shape_preset, scale=scale,
                dry=dry)
        new_shapes.append(make_nurbs_sphere_node)

    ensure_names_are_dry(new_shapes, dry)

    return new_shapes


def create_joint(core_name: str=DefaultNames.JOINT,
                 matrix: list[float]=None,
                 naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
                 rig_dag_type: RigDagType=RigDagType.JOINT,
                 parent: Transform=None,
                 shape_type: MayaShapeType=None,
                 side=None,
                 radius: float=1.0,
                 rotate_order: RotateOrder=RotateOrder.XYZ,
                 extra_part: str=None,
                 scale=None,
                 shape_direction=None,
                 shape_preset=None,
                 inverse_scale: bool=True,
                 dry: bool=False):
    """
    Return a new joint item with a suffix _skin
    Args:
        core_name:
        matrix:
        naming_convention:
        rig_dag_type:
        parent:
        shape_type:
        side:
        radius:
        rotate_order: Optional rotate order (defaults to xyz)
        extra_part:
        scale:
        shape_direction:
        shape_preset:
        inverse_scale: Set to False if you don't want the parent's
        scale attribute to be connected into the new joint's scale attribute
        (which is Maya default behavior if parent is a joint).
        dry:

    Returns:
        Newly created joint

    Raises:
        ValueError: If newly created joint's rotation is not 0, 0, 0.
    """
    if side is None:
        side = MayaSide.CENTER

    check_type(side, str)
    check_type(naming_convention, MayaNamingConvention,'naming_convention')

    joint_name = naming_convention.get_name(core_name=core_name,
                                            item_type=rig_dag_type,
                                            extra_part=extra_part, side=side)
    if dry:
        return joint_name

    new_joint = dag_node(name=joint_name,
                         rig_dag_type=rig_dag_type,
                         parent=parent,
                         shape_type=shape_type,
                         matrix=matrix,
                         scale=scale,
                         shape_direction=shape_direction,
                         shape_preset=shape_preset,
                         rotate_order=rotate_order,
                         inverse_scale=inverse_scale)

    joint_name =f'{new_joint}'
    reset_xform(joint_name, t=False, r=True, s=False)

    check_joint_rotations_are_null(joint_name)
    set_joint_radius(f'{new_joint}', radius)
    set_joint_side(new_joint, side)
    return new_joint


def create_skin_joint(core_name: str=DefaultNames.JOINT,
                      matrix: list[float]=None,
                      naming_convention: MayaNamingConvention=None,
                      parent: Transform=None,
                      shape_type: MayaShapeType=None,
                      side=None,
                      radius: float=None,
                      rotate_order: RotateOrder=RotateOrder.XYZ,
                      extra_part: str=None,
                      scale=None,
                      shape_direction=None,
                      shape_preset=None,
                      inverse_scale=True):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.SKIN_JOINT, parent=parent,
                        shape_type=shape_type, side=side, radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_base_joint(core_name: str=DefaultNames.JOINT,
                      matrix: list[float]=None,
                      naming_convention: MayaNamingConvention=None,
                      parent: Transform=None,
                      shape_type: MayaShapeType=None,
                      side=None,
                      radius: float=1.0,
                      rotate_order: RotateOrder=RotateOrder.XYZ,
                      extra_part: str=None,
                      scale=None,
                      shape_direction=None,
                      shape_preset=None,
                      inverse_scale: bool=True,
                      dry: bool=False):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.BASE_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale,
                        dry=dry)


def create_fk_joint(core_name: str=DefaultNames.JOINT,
                    matrix: list[float]=None,
                    naming_convention: MayaNamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShapeType=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    rotate_order: RotateOrder=RotateOrder.XYZ,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None,
                    inverse_scale=True):
    return create_joint(core_name=core_name, matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.FK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type, side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_ik_joint(core_name: str=DefaultNames.JOINT,
                    matrix: list[float]=None,
                    naming_convention: MayaNamingConvention=None,
                    parent: Transform=None,
                    shape_type: MayaShapeType=None,
                    side=None,
                    radius: float=None, extra_part: str=None,
                    rotate_order: RotateOrder=RotateOrder.XYZ,
                    scale=None,
                    shape_direction=None,
                    shape_preset=None,
                    inverse_scale: bool=True):
    return create_joint(core_name=core_name,
                        matrix=matrix,
                        naming_convention=naming_convention,
                        rig_dag_type=RigDagType.IK_JOINT,  # specific
                        parent=parent,
                        shape_type=shape_type,
                        side=side,
                        radius=radius,
                        rotate_order=rotate_order,
                        extra_part=extra_part,
                        scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        inverse_scale=inverse_scale)


def create_surface_shape(shape,
                         shape_preset: ShapePreset,
                         scale=DEFAULT_SCALE,
                         dry: bool=False) -> MakeNurbSphere | str:
    nodes_dict = {ShapePreset.SPHERE: MayaDgType.MAKE_NURB_SPHERE, }
    node_type = nodes_dict[shape_preset].value
    name = f'{shape.nodeName()}_{node_type}'
    if dry:
        return name

    make_node = pm.createNode(node_type, name=name)
    if hasattr(make_node, 'radius'):
        make_node.radius = max(scale)
    pm.connectAttr(make_node.outputSurface, shape.create)
    return make_node
