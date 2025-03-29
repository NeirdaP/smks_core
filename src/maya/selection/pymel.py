from typing import Any, Union, List

from pymel import core as pm
from pymel.core.nodetypes import Transform, Joint, Lattice
from pymel.core.general import (MeshVertex, MeshEdge, MeshFace, PyNode,
                                NurbsCurveCV)

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.dag.shapes.constants import (PM_COMPONENT_TYPES,
                                                           PM_DEFORMABLE_TYPES)

from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.enums import MayaXform


def get_related_transform(item: Any) -> Transform:
    """
    Args:
        item:
    Returns:
        item if it is a transform node, or the transform related to
        item (assuming it is a component).
    """
    if isinstance(item, pm.nt.Transform):
        return item
    elif isinstance(item, (MeshVertex, MeshEdge, MeshFace)):
        return item.node().getTransform()


def get_related_transforms(items: List[Any]) -> List[Transform]:
    return list({get_related_transform(_) for _ in items})


def get_selected_attributes(main=True, shape=True, history=True, output=True):
    """Return Selected Attributes from the Channel Box."""
    # channel_box = 'mainChannelBox'
    channel_boxes = pm.lsUI(type='channelBox')
    channel_box = channel_boxes[0]
    return_list = []

    settings = []

    fields = []
    if main:
        fields.append('main')
    if shape:
        fields.append('shape')
    if history:
        fields.append('history')
    if output:
        fields.append('output')
    for field in fields:
        settings.append((f'{field}ObjectList',
                         f'selected{field.capitalize()}Attributes'))
    for obj_setting, attr_setting in settings:

        # Get Objects
        object_dict = {'query': True, obj_setting: True}
        objects = pm.channelBox(channel_box, **object_dict)

        if objects:
            # Get Attributes
            attributes_dict = {'query': True, attr_setting: True}
            attributes = pm.channelBox(channel_box, **attributes_dict)

            if attributes:
                for obj in objects:
                    for attr in attributes:
                        return_list.append(pm.PyNode(f'{obj}.{attr}'))

    if not return_list:
        LOGGER.warning('No attribute selected')
    return return_list


def get_selected_items_of_type(item_type, ordered_selection=False) -> list:
    """Return a list."""
    if ordered_selection:
        return pm.ls(type=item_type, orderedSelection=ordered_selection)
    else:
        return pm.ls(type=item_type, selection=True)


def get_selected_cameras():
    return get_selected_items_of_type('camera')


def get_selected_joints() -> List[Joint]:
    """Return selected items of type joint."""
    return pm.ls(sl=True, type=MayaXform.JOINT.value)


def get_selected_vertices(ex=True) -> List[MeshVertex]:
    """Return selected Vertices."""
    return pm.filterExpand(ex=ex, sm=31)


def get_selected_edges(ex=True) -> List[MeshEdge]:
    """Return selected Edges."""
    return pm.filterExpand(ex=ex, sm=32)


def get_selected_faces(ex=True) -> List[MeshFace]:
    """Return selected Faces."""
    return pm.filterExpand(ex=ex, sm=34)


def get_selected_cvs(ex=True) -> List[NurbsCurveCV]:
    """Return selected Control Vertices."""
    return pm.filterExpand(ex=ex, sm=28)


def get_selected_components_of_shape_type(typ,
                                          ordered_selection=False) -> list:
    selected_items = get_selected_items(ordered_selection=ordered_selection)
    components = []
    for item in selected_items:
        if type(item) in PM_COMPONENT_TYPES:
            components.append(item)
    return list(components)


def get_selected_deformables(ordered_selection=False) -> list:
    """Return Selected deformables."""
    deformables = []
    for typ in PM_DEFORMABLE_TYPES:
        items = get_selected_items_of_shape_type(
                typ, ordered_selection=ordered_selection)
        deformables.extend(items)
    return deformables


def get_selected_components(ordered_selection=False, indent=0) -> list:
    components = []
    LOGGER.debug('Getting selected components...')
    for typ in PM_COMPONENT_TYPES:
        items = get_selected_components_of_shape_type(
            typ=typ, ordered_selection=ordered_selection)
        components.extend(items)
    return components



def get_selected_ffds() -> List[Lattice]:
    return get_selected_items_of_shape_type(MayaShapeType.LATTICE)


def get_last_selected_ffd() -> Lattice:
    selected_ffds = get_selected_ffds()
    if not get_selected_ffds:
        return None
    return selected_ffds[-1]


def get_selected_locators(ordered_selection=False) -> list:
    """Return Selected Locators."""
    return get_selected_items_of_shape_type(MayaShapeType.LOCATOR,
                                            ordered_selection=ordered_selection)


def get_selected_sets() -> list:
    """Return Selected Sets."""
    return pm.ls(sl=True, type=MayaDgType.OBJECT_SET)


def get_selected_reference():
    """Return selected Reference."""
    return pm.ls(ls=True, type=MayaDgType.REFERENCE)


def get_selected_meshes(ordered_selection=False):
    """Return every selected item that is or has a mesh shape."""
    return get_selected_items_of_shape_type(
        MayaShapeType.MESH, ordered_selection=ordered_selection)


def get_selected_curves(ordered_selection=False):
    """Return every selected item that is or has a nurbsCurve shape."""
    return get_selected_items_of_shape_type(
            MayaShapeType.NURBS_CURVE, ordered_selection=ordered_selection)


def get_selected_non_linears(ordered_selection=False):
    """Return Selected NonLinear deformers."""
    return get_selected_items(ordered_selection=ordered_selection,
                              typ=MayaDgType.NON_LINEAR.value)


def get_selected_squash_handle(ordered_selection=False):
    return get_selected_items_of_shape_type(
            MayaShapeType.DEFORM_SQUASH, ordered_selection=ordered_selection)


def get_selected_bend_handle(ordered_selection=False):
    return get_selected_items_of_shape_type(
            MayaShapeType.DEFORM_BEND, ordered_selection=ordered_selection)


def get_selected_non_linear_handles(ordered_selection=False):
    return get_selected_items_of_shape_type(
        ordered_selection=ordered_selection, typ=['deformSquash', 'deformBend'])


def get_selected_deformers() -> list:
    """Get deformers list."""
    selected_deformers = []
    selected_items = get_selected_items()
    for item in selected_items:
        if type(item) is pm.nt.NonLinear:
            selected_deformers.append(item)
        elif type(item) in TRANSFORM_TYPES:
            raw_connections = pm.listConnections(item, s=True)
            if raw_connections:
                connections = list(set(raw_connections))
                for connection in connections:
                    if type(connection) in pm.nt.NonLinear:
                        selected_deformers.append(connection)

    amount = len(selected_deformers)
    return selected_deformers

def validate_single_shape_type(
        single_element: Union[str, MayaShapeType]) -> str:
    if isinstance(single_element, str):
        return single_element
    elif isinstance(single_element, MayaShapeType):
        return single_element.value

def validate_shape_type(
        input_value: Union[MayaShapeType, List[MayaShapeType]]) -> List[str]:
    valid_shape_type = []
    if isinstance(input_value, (list, tuple)):
        for sub_element in input_value:
            valid_shape_type.append(validate_single_shape_type(sub_element))
    elif isinstance(input_value, (str, MayaShapeType)):
        valid_shape_type.append(validate_single_shape_type(input_value))
    else:
        raise ValueError('')

    return valid_shape_type

def get_selected_items_of_shape_type(shape_type: MayaShapeType,
                                     ordered_selection: bool=False):
    """Return Selected Items of Shape Type."""

    shape_type = validate_shape_type(shape_type)
    selected_items = get_selected_items(ordered_selection=ordered_selection)
    transforms = []
    for item in selected_items:
        shapes = pm.listRelatives(item, shapes=True, typ=shape_type)
        if shapes and item not in transforms:
            transforms.append(item)
    return list(transforms)


def get_maya_nodes(node_type: MayaDgType=None) -> List[PyNode]:
    if node_type in MayaDgType:
        node_types = [node_type.value]
    elif isinstance(node_type, (tuple, list)):
        node_types = [_.value for _ in node_type]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type} of type: {type(node_type)}')
    return pm.ls(type=node_types, sl=True)


def get_selected_transforms(ordered_selection: bool=False) -> List[Transform]:
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    selected_transforms = pm.ls(type=MayaXform.TRANSFORM.value, sl=True)
    return selected_transforms


def get_selected_items(os: bool=False, fl: bool=False,
                       ordered_selection: bool=False, typ: str=None) -> list:
    """

    Args:
        os: ordered selection
        fl: flatten
        ordered_selection:
        typ: node type

    Returns:

    """
    ls_arguments = {'fl': fl, 'sl': True, 'long': True}
    if os or ordered_selection:
        ls_arguments['sl'] = False
        ls_arguments['os'] = True

    if typ:
        ls_arguments['typ'] = typ

    selected_items = pm.ls(**ls_arguments)
    if not selected_items:
        LOGGER.warning('No item selected')
    return selected_items

def get_ordered_selected_items():
    return get_selected_items(os=True, fl=True)


def select_items(items: Union[list, tuple], replace: bool=True):
    """
    Select Specified items in a replacement fashion (by default).
    Args:
        items: list of Maya nodes to select.
        replace: optional argument to replace the current selection default is
        True.
    """
    valid_items_types = list, tuple
    if not isinstance(items, valid_items_types):
        raise TypeError(f'Expected items argument of type {valid_items_types}'
                        f', got {type(items)}')
    return pm.select(items, replace=replace)
