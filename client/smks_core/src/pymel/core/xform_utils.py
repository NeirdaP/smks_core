from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import Transform

from smks_core.src.smks_utils.maths import AXES
from smks_core.src.smks_utils.python import check_type
from .nodes.attributes.utils import connect_attribute_lists

# Local Relative Imports
from .nodes.dag.xforms import PM_TRANSFORM_TYPES
from smks_core.src.maya.core.nodes.dag.hierarchy import add_null
from smks_core.src.maya.core.nodes.dg import MayaDgType
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION)
from smks_core.src.smks_utils.logging import LOGGER, SPACE


def get_xform_incoming_connection_nodes(transform):
    check_type(transform, PM_TRANSFORM_TYPES, "transform")
    input_connections = set()
    for attr in 'trs':
        full_attr = f'{transform}.{attr}'
        connections = pm.listConnections(full_attr)
        for connection in connections:
            input_connections.add(connection)
        for axis in AXES:
            connections = pm.listConnections(f'{full_attr}{axis}')
        for connection in connections:
            input_connections.add(connection)

    return input_connections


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
