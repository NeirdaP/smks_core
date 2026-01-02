# Maya
from maya import cmds, mel

# Core - Exception
from smks_core.src.exceptions import TransformError

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.exceptions import MayaNodeTypeError
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.type_utils import get_node_type

# Local
from .transforms.enums import MayaXform
from .shapes.constants import (SHAPE_TYPES,
                               DEFORMABLE_TYPES, COMPONENT_NAMES)
from .shapes.nurbs_curves.presets.constants import (AXIS_TO_ROTATION_DICT,
                                                    DEFAULT_ORIENTATION)


def get_anims_controllers() -> list[str]:
    """
    Returns:
        A list of every transform or joint node which name ends with "_anim".
    """
    return cmds.ls('*_anim',
                   type=(MayaXform.TRANSFORM.value, MayaXform.JOINT.value))


def validate_inputs(rig_dag_type, transform_type, parent):
    if not rig_dag_type and not transform_type and not parent:
        raise TransformError(f'Expected either a rig_dag_type, a '
                             f'transform_type or a parent, got: '
                             f'{transform_type}, {parent}.')


def validate_transform(transform: str):
    """Make sure that the created transform is one of the expected types"""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)


def get_shape_atomic_components(shape: str):
    """Get Shape Atomic Component."""

    if not check_homonyms(shape):
        return []

    object_type = cmds.objectType(shape)
    if not object_type in DEFORMABLE_TYPES:
        raise MayaNodeTypeError(f'Expected a shape, got: {shape} of type: '
                                f'{object_type}.')
    component_name = COMPONENT_NAMES.get(object_type)
    if not component_name:
        raise TypeError(f'No component_name could be found for object_type: '
                        f'{object_type}')

    pattern = f'{shape}.{component_name}'

    atomic_components = cmds.ls(pattern, fl=True)
    return atomic_components


def get_atomic_components(items: list[str]) -> list[str]:
    """
    Get Atomic Components.

    returns a list of atomic components:
        - vertices (mesh),
        - lattice points (lattice),
        - control vert (nurbs)
    from selected items (which can be components or objects)
    """
    check_type(items, (list, tuple), 'items')
    # Convert Items into vertices
    stored_selection = cmds.ls(sl=True)

    if not items:
        raise RuntimeError('No items provided to get atomic components from.')

    plural = 's' if len(items) > 1 else ''
    import logging
    atomic_components = []
    for item in items:
        item = str(item)
        if '.' in item:
            cmds.select(item, replace=True)
            if '.e' in item or '.f' in item:
                mel.eval('ConvertSelectionToVertices;')
            atomic_components.extend(cmds.ls(sl=True, fl=True))
            cmds.select(clear=True)
        else:
            # item_type = pm.objectType(item)
            if get_node_type(item) in MayaXform:
                shapes = cmds.listRelatives(
                    item, shapes=True, fullPath=True, noIntermediate=True)
                for shape in shapes:
                    shape_type = cmds.objectType(shape)
                    if not shape_type in SHAPE_TYPES:
                        raise MayaNodeTypeError('Expected shape type of '
                                                f'type: {SHAPE_TYPES}, '
                                                f'got: {shape_type}.')
                    if shape_type == 'locator':
                        atomic_components.append(item)
                    else:
                        atomic_components.extend(
                            get_shape_atomic_components(shape))
            else:
                atomic_components.extend(get_shape_atomic_components(item))

    atomic_components_list = []
    for component in atomic_components:
        if component not in atomic_components_list:
            atomic_components_list.append(component)

    cmds.select(stored_selection, replace=True)
    LOGGER.setLevel(logging.INFO)
    return atomic_components


def scale_shapes(transform: str, scale: Vector3=(1, 1, 1)):
    """Scale Shapes."""
    if not cmds.objExists(transform):
        raise RuntimeError(f"Given item {transform} doesn't exist")
    components = get_atomic_components([transform])
    cmds.select(clear=True)
    sx, sy, sz = scale
    cmds.scale(components, scale)


def rotate_shapes(item, rotation: Vector3=(0, 0, 0)):
    """Rotate Shapes."""
    components = get_atomic_components([item])
    cmds.xform(components, rotation=rotation)


def set_lib_curve_direction(transform: str, direction):
    """Set lib curve direction."""
    assert cmds.objectType(transform) in (MayaXform.TRANSFORM.value,
                                          MayaXform.JOINT.value)
    LOGGER.debug(f'direction: {direction}')
    rotation_dict = AXIS_TO_ROTATION_DICT
    LOGGER.debug(f'rotation_dict: {rotation_dict}')
    rotation = AXIS_TO_ROTATION_DICT.get(tuple(direction), DEFAULT_ORIENTATION)
    LOGGER.debug(f'Rotating shapes of rotation value: {rotation} ...')
    rotate_shapes(item=transform, rotation=rotation)


def create_surface_shape(shape, shape_preset, scale):
    NotImplemented()


def list_incomming_connections(attribute: str) -> list[str]:
    return cmds.listConnections(attribute, s=True, d=False, p=True)


def break_connections(attribute: str):
    connections = list_incomming_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')

    if connections:
        LOGGER.warning(f'{attribute} has {len(connections)} incoming '
                       f'connections. Disconnecting them.')
        for connection in connections:
            cmds.disconnectAttr(connection, attribute)

    connections = list_incomming_connections(attribute)
    LOGGER.info(f'{attribute} {connections=}')


def _nodes_are_joints(nodes: list[str]):
    return all([cmds.objectType(_) == MayaXform.JOINT.value for _ in nodes])


def set_inverse_scale(transform: str, parent: str, inverse_scale: bool):
    nodes_are_joints = _nodes_are_joints([transform, parent])
    if inverse_scale and nodes_are_joints:
        try:
            cmds.connectAttr(f"{parent}.scale",
                             f"{transform}.inverseScale")
        except Exception as e:
            LOGGER.warning(str(e))

    if not inverse_scale and nodes_are_joints:
        break_connections(f"{transform}.inverseScale")


def get_selected_joints() -> list[str]:
    """Return selected items of type joint."""
    return cmds.ls(sl=True, type=MayaXform.JOINT.value)
