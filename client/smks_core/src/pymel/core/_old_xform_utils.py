from typing import List

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.src.maya.core.nodes.xforms.constants import (DEFAULT_SCALE,
                                                            MAYA_IDENTITY)
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import create_transform
from smks_core.src.smks_utils.maths import Vector3


@undoable
def transform(
        core_names,
        matrices: List = None,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        scale: Vector3 = DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError(f'Expected core_names of type {valid_core_names_types}'
                        f', got {type(core_names)}')
    transforms = []

    if matrices is None:
        matrices = []

    for i, core_name in enumerate(core_names):
        if len(matrices) == len(core_names):
            matrix = matrices[i]
        else:
            matrix = list(MAYA_IDENTITY)
        new_transform = create_transform(
            core_name=core_name,
            matrix=matrix,
            naming_convention=naming_convention,
            parent=None,
            side=None,
            scale=scale)
        transforms.append(new_transform)
    return transforms
