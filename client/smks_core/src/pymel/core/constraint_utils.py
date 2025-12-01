from pymel import core as pm

# Core - Maya
from smks_core.src.maya.core.nodes.constraints.get.pymel import (
    get_maya_constraint)

# Pymel - Core
from smks_core.src.pymel.core.nodes.dag.xforms import PM_TRANSFORM_TYPES


def check_constraint_leaders(leaders):
    """
    Check if the provided leaders are of the expected type.

    Parameters:
    - leaders (iterable): Iterable containing leader objects to be checked.

    Raises:
    - TypeError: If any leader is not of the expected type.

    Example:
    ```
    # Assuming leaders_list is a list of leader objects
    check_constraint_leaders(leaders_list)
    ```
    """
    for leader in leaders:
        if not isinstance(leader, PM_TRANSFORM_TYPES):
            raise TypeError(f'Expected leader of type {PM_TRANSFORM_TYPES}, '
                            f'got {type(leader)}')


def create_constraint(
        leaders, follower, constraint_type, maintain_offset=False):
    """
    Create a constraint of the given constraint_type.

    from given leader item onto given follower item.
    """
    check_constraint_leaders(leaders)
    maya_constraint_func = get_maya_constraint(f'{constraint_type}Constraint')

    locked_attrs = []
    # Un-Lock attrs
    for channel in 'trs':
        for axis in 'xyz':
            attr = pm.PyNode(f'{follower}.{channel}{axis}')
            if attr.get(lock=True):
                locked_attrs.append(attr)
                attr.set(lock=False)

    new_constraint_nodes = maya_constraint_func(leaders, follower,
                                                mo=maintain_offset)

    # Re-Lock attrs
    for attr in locked_attrs:
        attr.set(lock=True)
    return new_constraint_nodes
