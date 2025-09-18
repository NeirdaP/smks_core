# Standard Libraries
from typing import Union, List, Optional

# Pymel
import pymel.core as pm
from pymel.core import MeshVertex, MeshEdge, MeshFace, NurbsCurveCV
from pymel.core.nodetypes import Transform, Joint, Lattice

# Core - Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Maya
from smks_core.src.maya.nodes.dag.shapes.constants import (PM_COMPONENT_TYPES,
                                                           TYPED_SHAPE_TYPES,
                                                           COMPONENT_FILTERS_AS_INTS)
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.enums import MayaNode
from smks_core.src.maya.nodes.node_types import validate_shape_type
from smks_core.src.maya.nodes.xforms.cmds import TRANSFORM_TYPES
from smks_core.src.maya.nodes.xforms.enums import MayaXform
from smks_core.src.python.object_types import check_type, check_types


# region Public Functions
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


def get_selected_transforms(ordered_selection: bool=False) -> List[Transform]:
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    selected_transforms = pm.ls(type=MayaXform.TRANSFORM.value, sl=True)
    return selected_transforms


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


def get_selected_items_of_type(item_type: MayaNode,
                               ordered_selection=False) -> List:
    """Return a list."""
    if isinstance(item_type, (list, tuple)):
        check_types(item_type, MayaNode, 'item_type')
    else:
        check_type(item_type, MayaNode, 'item_type')

    if ordered_selection:
        return pm.ls(type=item_type.value, orderedSelection=ordered_selection)
    else:
        return pm.ls(type=item_type.value, selection=True)


def get_selected_cameras():
    return get_selected_items_of_shape_type(MayaShapeType.CAMERA)


def get_selected_joints(ordered_selection=False) -> List[Joint]:
    """Return selected items of type joint."""
    return get_selected_items_of_type(MayaXform.JOINT,
                                      ordered_selection=ordered_selection)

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


def get_selected_components_of_shape_type(typ: str,
                                          ordered_selection=False) -> list:
    selected_items = get_selected_items(ordered_selection=ordered_selection,
                                        typ=typ)
    components = []
    for item in selected_items:
        if type(item) in PM_COMPONENT_TYPES:
            components.append(item)
    return list(components)


def get_selected_deformables(ordered_selection=False) -> list:
    """Return Selected deformables."""
    deformables = []
    for _ in TYPED_SHAPE_TYPES:
        LOGGER.info(f'_: {_}')
        items = get_selected_items_of_shape_type(
                _, ordered_selection=ordered_selection)
        deformables.extend(items)
    return deformables


def get_selected_deformable_names(ordered_selection=False) -> List[str]:
    """Return Selected deformables."""
    deformables = []
    for _ in TYPED_SHAPE_TYPES:
        LOGGER.info(f'_: {_}')
        items = get_selected_items_of_shape_type(
                _, ordered_selection=ordered_selection)
        deformables.extend(items)
    return deformables


def get_selected_components(ordered_selection=False) -> list:
    LOGGER.info(f'Getting selected components (selectionMask: '
                f'{COMPONENT_FILTERS_AS_INTS})...')
    # for typ in PM_COMPONENT_TYPES:
    #     items = get_selected_components_of_shape_type(
    #         typ=typ, ordered_selection=ordered_selection)
    #     components.extend(items)
    return pm.filterExpand(selectionMask=COMPONENT_FILTERS_AS_INTS)


def get_selected_ffds() -> List[Lattice]:
    return get_selected_items_of_shape_type(MayaShapeType.LATTICE)


def get_last_selected_ffd() -> Optional[Lattice]:
    selected_ffds = get_selected_ffds()
    if not get_selected_ffds:
        return None
    return selected_ffds[-1]


def get_selected_locators(ordered_selection=False) -> list:
    """Return Selected Locators."""
    return get_selected_items_of_shape_type(
            MayaShapeType.LOCATOR, ordered_selection=ordered_selection)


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
            ordered_selection=ordered_selection,
            typ=['deformSquash', 'deformBend'])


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


def get_selected_items_of_shape_type(shape_type: MayaShapeType,
                                     ordered_selection: bool=False):
    """Return Selected Items of Shape Type."""

    shape_type = validate_shape_type(shape_type)
    LOGGER.info(f'shape_type: {shape_type}')
    selected_items = get_selected_items(ordered_selection=ordered_selection)
    transforms = []
    for item in selected_items:
        shapes = pm.listRelatives(item, shapes=True,
                                  typ=shape_type)
        if shapes and item not in transforms:
            transforms.append(item)
    return list(transforms)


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

    LOGGER.info(f'ls_arguments: {ls_arguments}')
    selected_items = pm.ls(**ls_arguments)
    if not selected_items:
        LOGGER.warning('No item selected')
    return selected_items


def get_ordered_selected_items():
    return get_selected_items(os=True, fl=True)
# endregion
