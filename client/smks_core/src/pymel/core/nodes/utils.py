from __future__ import annotations

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode, Attribute
from pymel.core.datatypes import Vector
from pymel.core.nodetypes import MultiplyDivide, Transform

from smks_core.src.maya.core.nodes.attributes import XFORM_ATTRIBUTES
# Core - Utils
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.linguistics.naming_utils import (
    get_matching_item_to_snap, get_matching_target_item)
from smks_core.src.smks_utils.logging import LOGGER, SPACE
from smks_core.src.smks_utils.maths import Vector3
from smks_core.src.smks_utils.python import check_type
from smks_core.src.smks_utils.python.lists import (get_matching_items,
                                                   get_mismatching_items)

# Core - Maya
from smks_core.src.maya.core.decorators import undoable, undoable_break
from smks_core.src.maya.rigging.matrix_switch import connect_control_attr

from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_multiple_attrs)
from smks_core.src.maya.core.nodes.attributes.enums import RotateOrder
from smks_core.src.maya.core.nodes.attributes.validator_utils import (
    check_input_attrs)
from smks_core.src.maya.core.nodes.dag.constants import TRANSFORM_TYPES
from smks_core.src.maya.core.nodes.dag.hierarchy import add_nulls, add_null
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType

from smks_core.src.maya.core.nodes.dag.transforms.enums import (
    JointDisplayModes, MayaXform)
from smks_core.src.maya.core.nodes.dg import MayaDgType, RigDgType
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.local_rotation_axes import (
    hide_items_local_axes)
from smks_core.src.maya.naming_conventions import (DEFAULT_NAMING_CONVENTION,
                                                   MayaNamingConvention)
from smks_core.src.maya.rigging.attributes import (
    get_alt_attributes_from_mismatching_attributes)

# Local Relative Imports
from .attributes.utils import (add_control_attr, get_incoming_connections,
                               get_in_msh, set_dest_attrs_from_source_attrs,
                               get_node_attrs, connect_attribute_lists)
from .constraint_utils import constraint_snap
from .dag.dag_node_utils import dag_node
from .dag.utils import snap_items
from .dg.utils import dg_node, create_matrix_nodes
from .dag.xforms.joints import set_draw_style
from .selection import get_selected_transforms, select_items


def get_maya_nodes(node_type: MayaDgType=None) -> list[PyNode]:
    if node_type in MayaDgType:
        node_types = [node_type.value]
    elif isinstance(node_type, (tuple, list)):
        node_types = [_.value for _ in node_type]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type} of type: {type(node_type)}')
    return pm.ls(type=node_types, sl=True)


def add_null_parents_to_selected_transforms():
    """Create nulls above selected transforms."""
    selected_transforms = get_selected_transforms()
    nulls = add_nulls(selected_transforms)
    LOGGER.info(f"Created {len(nulls)} null{plural(nulls)} from"
                f" {len(selected_transforms)} selected transforms.")
    select_items(selected_transforms)


@undoable_break
def matrix_switch(leaders, follower, controller=None, default_leader_index=0,
                  t=True, r=True, s=True, sh=True, use_prefix=True):
    if not leaders:
        raise RuntimeError('No leader provided')
    if not follower:
        raise RuntimeError('No follower provided')
    for leader in leaders:
        if not cmds.objExists(leader):
            raise RuntimeError(f'leader {leader} does not exist')
    if not cmds.objExists(follower):
        raise RuntimeError(f'follower {follower} does not exist')

    LOGGER.debug(f'{SPACE}leaders: {leaders}')
    LOGGER.debug(f'{SPACE}follower: {follower}')

    if not controller:
        controller = follower

    prefix = ''
    if use_prefix:
        prefix = follower
        LOGGER.debug(f'Using prefix: {prefix}')
    control_attr = add_control_attr(controller, leaders, default_leader_index,
                                    prefix=prefix)

    decompose_matrix_nodes = {}
    for leader in leaders:
        mult_matrix, decompose_matrix = create_matrix_nodes(leader, follower)
        decompose_matrix_nodes[leader] = decompose_matrix

    connect_control_attr(leaders, follower, control_attr,
                         decompose_matrix_nodes, t=t, r=r, s=s, sh=sh)


def get_connected_nodes_of_type(node: str, node_type: MayaDgType):
    if not isinstance(node_type, MayaDgType):
        raise TypeError(f"Expected {node_type} to be of type: {MayaDgType}, "
                        f"got: {node} of type: {type(node).__name__}")
    str_node_type = node_type.value
    LOGGER.debug(f"Getting connected nodes of type: {str_node_type} from "
                 f"node: {node}...")
    # return list(set(node.listConnections(node, type=str_node_type)))
    return list(set(cmds.listConnections(node, type=str_node_type) or []))


def get_connected_make_nurb_sphere_nodes(node: str):
    return get_connected_nodes_of_type(node, MayaDgType.MAKE_NURB_SPHERE)


def get_multiple_shaped_items(items=None):
    if items is None:
        items = []
    multiple_shaped_items = []
    if not items:
        items = pm.ls(type='transform')
    LOGGER.info(len(items))
    for item in items:
        shapes = item.getShapes()
        if len(shapes) > 1:
            multiple_shaped_items.append(item)

    for item in multiple_shaped_items:
        LOGGER.info(str(item))
    return multiple_shaped_items


def add_circle_shape_to_joint(joint):
    """
    Add a NurbsCircle shape to given joint.
    Args:
        joint:

    Returns:

    """
    assert isinstance(joint, pm.nt.Joint), f'Expected joint, got: {joint}.'
    shape = pm.createNode('nurbsCurve', p=joint, n=f'{joint}Shape')
    circle_node = pm.createNode('makeNurbCircle', n=f'{joint}_mnc')
    circle_node.outputCurve.connect(shape.create)
    joint.radius.connect(circle_node.radius)
    shape.lineWidth.set(8)


def add_circle_shape_to_joints(joints):
    for joint in joints:
        add_circle_shape_to_joint(joint)


def convert_constraint_to_direct_connections(items):
    """
    Delete given item's constraints and replace them with attribute to
    attribute connections (translate > translate, etc...)
    :return:
    :rtype:
    """
    for item in items:
        connections = pm.listConnections(item, type='constraint')
        connections = set(connections)
        for constraint in connections:
            if not pm.ls(constraint, type='constraint'):
                continue
            print(f'constraint: {constraint}')
            targets = pm.listConnections(f'{constraint}.target',
                                         type='transform')
            # for target in targets:
            # print(f'target: {target} ({type(target)})')
            controllers = [target for target in targets if
                           not pm.ls(target, type='constraint')]
            controllers = set(controllers)
            print(f'found {len(controllers)} controllers')
            for ctrl in controllers:
                print(f'ctrl: {ctrl} ({type(ctrl)})')


@undoable
def transfer_node_in_connections(old_node, new_node, suffix='_bs'):
    incoming_connections = get_incoming_connections(old_node)

    LOGGER.info('incoming_connections:')
    for start, end in incoming_connections:
        LOGGER.info(f'{SPACE}- {start} ({type(start)}) -> {end} ({type(end)})')

        node = end.node()
        LOGGER.info('node: {} (type: {})'.format(node, type(node)))
        if node.name() != old_node.name():
            raise NameError(f'node.name() {node} != old_node.name() '
                            f'{old_node}')

        attr_name = end.attrName()
        new_end = pm.PyNode(f'{new_node}.{attr_name}{suffix}')

        LOGGER.info(f'{SPACE * 2}Connecting {start} -> {new_end} - ({end})')
        try:
            pm.disconnectAttr(start, end)
            pm.connectAttr(start, new_end, f=True)

        except Exception as e:
            print(e)


def select_in_msh(items):
    connected_mshs = []
    for item in items:
        in_msh = get_in_msh(item)
        LOGGER.debug(f'{SPACE}- {item}: {in_msh}')
        connected_mshs.append(in_msh)
    if len(items) != len(connected_mshs):
        raise RuntimeError('Not all given items have connected input meshes')
    pm.select(connected_mshs, r=True)


def get_connected_mshs(item, valid_types=(pm.nt.Mesh, )):
    # get connections
    connections = []

    connected_mshs = []
    for connection in connections:
        LOGGER.info(f'{SPACE * 1}- {connection}')
        if type(connection) not in valid_types:
            connected_mshs += get_connected_mshs(connection)


def check_attrs_dv(attr_a: pm.Attribute, attr_b: pm.Attribute):
    """
    Check if both custom attributes have identical default values.
    Args:
        attr_a:
        attr_b:

    Raises:
        ValueError: if attr_a and attr_b do not have the same default value.

    """
    dv_a = pm.addAttr(attr_a, q=True, dv=True)
    dv_b = pm.addAttr(attr_b, q=True, dv=True)
    if not dv_a == dv_b:
        raise ValueError(f'Expected same dv for attr_a {attr_a} and attr_b '
                         f'{attr_b}, got: {dv_a}, {dv_b}.')


def lock_rig(lock_by_suffix=True):
    """Lock Rig."""

    # Clean useless duplicates
    delete_useless_duplicates()

    # Hide items
    # items_to_hide = cmds.ls('*_skin', sn=True)
    # exceptions = cmds.ls('*_hand?_skin', sn=True)
    # for item in items_to_hide:
    #     if item not in exceptions:
    #         cmds.setAttr('{}.v'.format(item), 0, keyable=False)

    # Lock items
    if lock_by_suffix:
        items_to_lock = get_suffix_items(('skin', 'grp', 'null', 'ribbonJnt'))
    else:
        items_to_lock = get_shapeless_transforms()

    # Hide Rotation Axes
    hide_items_local_axes(items_to_lock)
    lock_items(items_to_lock)

    # Set Joint Draw Style to None
    try:
        set_draw_style(pm.ls(type='joint'), JointDisplayModes.NONE)
    except Exception as e:
        print(e)

    # Hide Setup grp
    setup_grp = pm.PyNode('setup_grp')
    try:
        # cmds.setAttr('.'.join([setup_grp, 'v']), 0)
        setup_grp.v.set(False)
    except Exception as e:
        print(e)

    # Delete items to delete
    to_delete_set = 'to_delete_set'
    try:
        items_to_delete = pm.sets(to_delete_set, q=True)
        pm.delete(items_to_delete)
    except Exception as e:
        print(e)


def treat_similar_attributes(source_item, destination_item, action,
                             search=None, replace=None):
    """Treat similar attributes."""
    matching_attrs, mismatching_attrs = get_nodes_matching_attributes(
            source_item, destination_item)
    source_attributes, destination_attributes = (
        get_alt_attributes_from_mismatching_attributes(tuple(matching_attrs),
                                                       mismatching_attrs,
                                                       search, replace))
    check_input_attrs(source_attributes, destination_attributes)

    source_attrs = [f'{source_item}.{attr}' for attr in source_attributes]
    dest_attrs = [f'{destination_item}.{attr}'
                  for attr in destination_attributes]
    if action == 'connect':
        # connect_attributes
        # connect_attribute_lists(source_attrs, dest_attrs)
        connect_multiple_attrs(source_attrs, dest_attrs)
    elif action == 'update':
        set_dest_attrs_from_source_attrs(source_attrs, dest_attrs)


def get_nodes_matching_attributes(
        item1: PyNode,
        item2: PyNode) -> tuple[list[str], tuple[list[str], list[str]]]:
    """

    Args:
        item1:
        item2:

    Returns:
        A list of matching attributes, and, if any, a zipped list of
        mismatching attributes
    """
    # source_attributes
    attributes1 = get_node_attrs(item1, ignore_parents_for_multi=True)
    attributes2 = get_node_attrs(item2)

    matching_attributes = get_matching_items(attributes1, attributes2)
    mismatching_attributes = get_mismatching_items(attributes1, attributes2)
    return matching_attributes, mismatching_attributes


def update_similar_attributes(source_item, destination_item, search=None,
                              replace=None):
    """Update similar attributes."""
    treat_similar_attributes(source_item, destination_item, 'update',
                             search=search, replace=replace)


def connect_similar_attributes(source_item, destination_item, search=None,
                               replace=None):
    """Connect similar attributes."""
    treat_similar_attributes(source_item, destination_item, 'connect',
                             search=search, replace=replace)


def delete_useless_duplicates():
    useless_duplicates = pm.ls('*skin1')
    if useless_duplicates:
        pm.delete(useless_duplicates)


def get_suffix_items(suffixes=('skin', 'grp', 'null', 'ribbonJnt')):
    return pm.ls([f'*_{_}' for _ in suffixes], type=['transform', 'joint'])


def get_shapeless_transforms(types=(TRANSFORM_TYPES[0])):
    transforms = pm.ls(typ=types, sn=True, long=True)
    shapeless_transforms = []
    for transform in transforms:
        if all([not transform.getShapes(),
                transform.type() in types,
                transform not in shapeless_transforms]):
            shapeless_transforms.append(transform)
    return shapeless_transforms


def lock_items(items_to_lock):
    for item in items_to_lock:
        for channel in ('t', 'r', 's'):
            for axis in ('x', 'y', 'z'):
                full_attr = pm.PyNode(f'{item}.{channel}{axis}')

                # if pm.lockNode(full_attr, q=True):
                if full_attr.get(lock=True):
                    continue
                else:
                    # pm.setAttr(full_attr, lock=True)
                    full_attr.set(lock=True)


def get_world_position_attr(transform,
                            naming_convention=DEFAULT_NAMING_CONVENTION):
    node_type = MayaDgType.DECOMPOSE_MATRIX
    node_name = naming_convention.compute_name(f'{transform}_ws_pos',
                                               item_type=node_type)
    world_position_dm = pm.createNode(node_type, n=node_name)
    pm.connectAttr(transform.worldMatrix[0], world_position_dm.inputMatrix)
    return world_position_dm.outputTranslate


def get_delta_vector(ws_pos_a_attr, ws_pos_b_attr, core_name, extra_part='',
                     naming_convention=DEFAULT_NAMING_CONVENTION):

    node_type = MayaDgType.PLUS_MINUS_AVERAGE
    node_name = naming_convention.compute_name(f'{core_name}_delta',
                                               item_type=node_type,
                                               extra_part=extra_part)
    delta_pma = pm.createNode(node_type, n=node_name)
    delta_pma.operation.set(2)

    # subtract world space position a vector, from ws position b
    pm.connectAttr(ws_pos_b_attr, delta_pma.input3D[0])
    pm.connectAttr(ws_pos_a_attr, delta_pma.input3D[1])
    return delta_pma.output3D


def build_node(
        item_type: MayaDgType | MayaShapeType | RigDagType | RigDgType,
        name: str,
        rotate_order: RotateOrder = RotateOrder.XYZ,
        parent=None):
    if isinstance(item_type, (MayaXform, MayaShapeType, RigDagType)):
        rig_dag_type = None
        transform_type = None
        shape_type = None
        if isinstance(item_type, RigDagType):
            rig_dag_type = item_type
        elif isinstance(item_type, MayaXform):
            transform_type = item_type
        elif isinstance(item_type, MayaShapeType):
            shape_type = item_type
        return dag_node(name,
                        rig_dag_type=rig_dag_type,
                        transform_type=transform_type,
                        shape_type=shape_type,
                        rotate_order=rotate_order,
                        parent=parent)
    elif isinstance(item_type, (MayaDgType, RigDgType)):
        # return build_dg_node(item_type, name, parent=parent)
        return dg_node(item_type, name, parent=parent)
    else:
        raise TypeError(f"Unsupported type: {item_type=}")


def build_multiply_divide_node(
        input1: list[float] | str | None | Vector3 | Vector,
        input2: list[float] | str | None | Vector3 | Vector,
        name: str) -> MultiplyDivide:
    node_type = MayaDgType.MULTIPLY_DIVIDE
    md = dg_node(node_type, name)

    for _input, digit in ((input1, 1), (input2, 2)):
        if _input is not None:
            dest_attribute = f"{md}.input{digit}"
            if isinstance(_input, (Vector3, tuple, list, Vector)):
                value = _input
                cmds.setAttr(dest_attribute, *value)
            elif isinstance(_input, Attribute):
                source_attribute = str(_input)
                cmds.connectAttr(source_attribute, dest_attribute)
            else:
                raise ValueError(f"Unrecognized value: {_input=}")

    assert isinstance(md, MultiplyDivide)
    return md


@undoable
def snap_by_name_pattern(
        target_suffix='_new_loc',
        selected_targets=True,
        constraint=False,
        force_unlock=False,
        delete_const=True):

    selected_items = pm.ls(sl=True)

    snapped_couples = []
    attrs_to_relock = []
    for item in selected_items:
        if selected_targets:
            target_item = str(item)
            item_to_snap = get_matching_item_to_snap(
                target_item, target_suffix=target_suffix)
        else:
            item_to_snap = str(item)
            target_item = get_matching_target_item(
                item_to_snap, target_suffix=target_suffix)

        if not pm.objExists(item_to_snap):
            LOGGER.warning("item_to_snap '{}'' does not exist.")
        if not pm.objExists(target_item):
            LOGGER.warning("target_item '{}'' does not exist.")

        locked = False
        for attr in XFORM_ATTRIBUTES:
            attribute = '.'.join([item_to_snap, attr])
            if pm.getAttr(attribute, lock=True):
                if not force_unlock:
                    locked = True
                else:
                    pm.setAttr(attribute, lock=False)
                    attrs_to_relock.append(attribute)

        if locked:
            LOGGER.warning(
                'Item {} has locked xform attributes and will be skipped. '
                'Use flag force_unlock if you want to snap locked items.')
            continue
        else:
            if constraint:
                constraint_snap(
                    item_to_snap, target_item, delete_const=delete_const)
            else:
                snap_items(
                    items_to_snap=[item_to_snap],
                    target_items=[target_item])
            snapped_couples.append([item_to_snap, target_item])

    for item_to_snap, target_item in snapped_couples:
        m1 = pm.xform(item_to_snap, q=True, ws=True, matrix=True)
        m2 = pm.xform(target_item, q=True, ws=True, matrix=True)
        for i, (a, b) in enumerate(zip(m1, m2)):
            tolerance = 0.0001
            if not -tolerance < a - b < tolerance:
                LOGGER.debug('Snap failed on couple: {1}.{0} - {2}.{0}'.format(
                    i, item_to_snap, target_item))

    for attr in attrs_to_relock:
        pm.setAttr(attr, lock=True)


@undoable
def add_cancel_null(
        item: Transform, cancel_attrs=('t',),
        naming_convention: MayaNamingConvention = DEFAULT_NAMING_CONVENTION):
    """Add a cancel null as parent of the given item."""
    check_type(item, Transform, 'item')
    root_null = None
    # root_null = add_null(item, 'root_null')
    root_null = add_null(item, extra_part='root',
                         naming_convention=naming_convention)

    # cancel_null = add_null(item, 'cancel_null')
    cancel_null = add_null(item, extra_part='cancel',
                           naming_convention=naming_convention)
    LOGGER.debug(f'cancel_null: {cancel_null}')

    LOGGER.debug(f'{SPACE}connecting {len(cancel_attrs)} attrs...')
    for attr in cancel_attrs:
        LOGGER.debug(f'{SPACE * 2}- {attr}')

        # Create multiplyDivide -------------------------------------------
        md_name = root_null.replace('_null', '_cancel_md')
        md = pm.createNode(MayaDgType.MULTIPLY_DIVIDE.value, n=md_name)
        # md_input1 = '.'.join((md, 'input1'))
        # md_input2 = '.'.join((md, 'input2'))
        # md_output = '.'.join((md, 'output'))

        item_attr = PyNode(f'{item}.{attr}')
        cancel_attr = PyNode(f'{cancel_null}.{attr}')
        md.input2.set([-1, -1, -1])

        connect_attribute_lists([item_attr], [md.input1])
        connect_attribute_lists([md.output], [cancel_attr])
    return root_null


@undoable
def add_cancel_nulls(items, cancel_attrs=('t',)):
    """Add cancel nulls as parent of each given items."""
    root_nulls = []
    renamed_items = []
    for item in items:
        root_null = add_cancel_null(item, cancel_attrs=cancel_attrs)
        root_nulls.append(root_null)
        renamed_items.append(item)
    return root_nulls, renamed_items
