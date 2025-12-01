# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode, Attribute
from pymel.core.nodetypes import Joint, Transform

# Core - Utils
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.logging import LOGGER, get_, SPACE
from smks_core.src.smks_utils.python import check_type

# Core - Maya
from smks_core.src.maya.decorators import undoable_break
from smks_core.src.maya.core.nodes.dg.dg_create import create_matrix_nodes
from smks_core.src.maya.rigging.matrix_switch import connect_control_attr

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.attributes.connections import (
    get_input_connections, connect_attributes, get_output_connections)
from smks_core.src.maya.core.nodes.attributes.duplicate import (
    duplicate_attribute)
from smks_core.src.maya.core.nodes.dag.hierarchy import add_nulls
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.core.nodes.dg.operation_nodes import (
    create_add_double_linear)

# Local Relative Imports
from .attributes import get_pymel_attribute_instance
from .attributes.constants import REPORT_ATTRIBUTE_IGNORE_TYPES
from .attributes.utils import add_control_attr
from .dag.xforms import PM_TRANSFORM_TYPES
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


def add_proxy_attribute(
        original_item: list[Transform | Joint],
        proxy_item: list[Transform | Joint],
        attribute_name: str,
        prefix: str=None,
        force: bool=True,
        lock: bool=False,
        _input: bool=False,
        output: bool=True,
        add: bool=False) -> Attribute:
    """
    Add a Proxy attribute named attribute_name from source_item into
    destination_item.
    Args:
        original_item: item carrying an attribute named attribute_name
        proxy_item: item on which new proxy attribute should be added
        attribute_name: name of the attribute to make a proxy for
        prefix: text added before the proxy attribute name (to
        avoid attribute name clashes).
        force: Forces the connection. If the destination is already
        connected, the old connection is broken and the new one made.
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.
        _input: Connects all original_item's incoming connections into the
        proxy instead and then outputs it back from proxy to original.
        output: Connects all original_item's outgoing connections into the
        proxy first and then outputs it back into the original connection
        destinations.
        add: If the argument is True, an addDoubleLinear node will be
        created and connected before input/output connection (depending on the
        input/output arguments states).

    Returns:
        New proxy attribute
    """
    check_type(original_item, PM_TRANSFORM_TYPES, 'original_item')
    check_type(proxy_item, PM_TRANSFORM_TYPES, 'proxy_item')
    check_type(attribute_name, str, 'attribute_name')

    LOGGER.debug(f'{get_(1)}- {attribute_name}')

    original_attribute = get_pymel_attribute_instance(original_item,
                                                      attribute_name)

    if original_attribute.type() in REPORT_ATTRIBUTE_IGNORE_TYPES:
        LOGGER.warning(f'source_attr {original_attribute} will be ignored '
                       f'because it\'s type is in '
                       f'{REPORT_ATTRIBUTE_IGNORE_TYPES}.')
        pass

    proxy_attribute = duplicate_attribute(original_attribute, proxy_item,
                                          prefix=prefix)

    if input and output:
        raise RuntimeError('Expected either input or output, got both.')

    kwargs = {'force': force, 'lock': lock}
    if input:
        LOGGER.info('input mode')
        # get input_connections
        input_connections = get_input_connections(original_attribute)
        LOGGER.info(f'Found {len(input_connections)} input_connections from '
                    f'original_attribute {original_attribute}')
        if len(input_connections) > 1:
            raise IndexError(f'Expected a single input connection for '
                             f'attribute {original_attribute}, got '
                             f'{len(input_connections)}.')
        input_connection = input_connections[0]

        if add:
            # if add mode is active, create an addDoubleLinear node and plug
            # existing input connection as input1 and new proxy attribute as
            # input 2, then plug output attribute (the sum result) back into
            # original_attribute (input + proxy > original)
            proxy_adl = create_add_double_linear(f'{attribute_name}_proxy')
            connect_attributes(input_connection, proxy_adl.input1, **kwargs)
            connect_attributes(proxy_attribute, proxy_adl.input2, **kwargs)
            connect_attributes(proxy_adl.output, original_attribute)
        else:
            # by default, connect the input connection into the new
            # proxy_attribute, then connect the proxy_attribute back into the
            # original_attribute (input > proxy > original)
            connect_attributes(input_connection, proxy_attribute, **kwargs)
            connect_attributes(proxy_attribute, original_attribute, **kwargs)
    elif output:
        LOGGER.info('output mode')
        # get output_connections
        output_connections = get_output_connections(original_attribute)
        LOGGER.info(f'Found {len(output_connections)} output_connections from '
                    f'original_attribute {original_attribute}')

        if add:
            proxy_adl = create_add_double_linear(f'{attribute_name}_proxy')
            connect_attributes(original_attribute, proxy_adl.input1, **kwargs)
            connect_attributes(proxy_attribute, proxy_adl.input2, **kwargs)
            final_proxy_attribute = proxy_adl.output
        else:
            final_proxy_attribute = proxy_attribute
            connect_attributes(original_attribute, proxy_attribute, **kwargs)
        for connection in output_connections:
            connect_attributes(final_proxy_attribute, connection, **kwargs)

    # Make new duplicated attribute appear on the channel box as keyable
    # and unlocked
    proxy_attribute.set(lock=False, channelBox=True)
    proxy_attribute.set(keyable=True)

    return proxy_attribute


def add_proxy_attributes(source_item: Transform | Joint,
                         destination_item: Transform | Joint,
                         attrs: list[str],
                         prefix: str=None,
                         lock: bool=False,
                         force: bool=1,
                         _input: bool=False,
                         output=True,
                         add: bool=False,
                         indent=0):
    """
    Add Proxy Attributes.

    - duplicate attribute onto dest item
    - Copy its value
    - re-connecting it from the new dest attribute
    Args:
        source_item:
        destination_item:
        attrs: list of attribute name
        prefix: prefix name to add before the duplicated attribute name
        lock: If the argument is true, the destination attribute is locked
        after making the connection. If the argument is false, the connection
        is unlocked before making the connection.
        force: Forces the connection. If the destination is already
        connected, the old connection is broken and the new one made.
        OLD ->
        specify the locked attribute behavior (-1 for ignore, 0 for raising
        errors when attributes are locked and 1 to force unlock and connection)
        _input:
        output:
        add:
        indent:

    Returns:
        new proxy attributes
    """
    if not isinstance(source_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_item of type {PM_TRANSFORM_TYPES}'
                        f', got {type(source_item)}')
    if not isinstance(destination_item, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a destination_item of type '
                        f'{PM_TRANSFORM_TYPES}, got {type(destination_item)}')
    if not isinstance(attrs, (list, tuple)):
        raise TypeError(f'Expected a list of attrs, got {str} {type(attrs)}')

    LOGGER.debug(f'{get_(0)}attrs ({attrs}): {len(attrs)}')
    LOGGER.debug(f'{get_(0)}source_item: {source_item}')
    LOGGER.debug(f'{get_(0)}destination_item: {destination_item}')
    proxy_attributes = []
    for attribute_name in attrs:
        proxy_attribute = add_proxy_attribute(source_item, destination_item,
                                              attribute_name, prefix=prefix,
                                              force=force, lock=lock,
                                              _input=_input, output=output,
                                              add=add)
        proxy_attributes.append(proxy_attribute)
    plural = 's' * (len(proxy_attributes) > 1)
    LOGGER.info(f'Successfully added {len(proxy_attributes)} '
                f'proxy_attribute{plural}.')
    return proxy_attributes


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
