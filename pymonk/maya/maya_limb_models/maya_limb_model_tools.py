from typing import List, Optional, Tuple, cast

from maya import cmds
from pymel.core import Attribute

from smks_core.logging import LOGGER, get_
from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.naming_conventions.sides import get_ordered_sides
from smks_core.maya.naming_conventions.tools import get_convention

from smks_core.maya.nodes.attributes.attribute_types import StringAttr
from smks_core.maya.nodes.attributes.get.cmds import (get_node_attribute_value)
from smks_core.maya.nodes.attributes.tools import (
    set_potentially_locked_attribute)
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.maya.nodes.tools import (add_model_attribute)

from smks_core.maya.pymel.virtual_instances.get import (list_virtual_instances,
                                                        get_virtual_instance)
from smks_core.maya.references.api import is_referenced

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import ExistingRootError, LimbTypeError
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.tools import get_build_type_from_limb_label
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.constants import ID_ATTR, ID_ATTR_TYPE, ID_TYPE
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.python.lists import print_list
from smks_core.python.object_types import check_type
from smks_core.python.time import measure_elapsed_time


def get_maya_limb_model(name: str) -> MayaLimbModel:
    return cast(MayaLimbModel, get_virtual_instance(name, MayaLimbModel))


def get_limb_models(ignore_referenced: bool=None) -> List[MayaLimbModel]:
    """

    Args:
        ignore_referenced: Set to True to ignore referenced limb models.

    Returns:
        List of limb models
    """
    limb_models = list_virtual_instances(MayaLimbModel, ID_ATTR, ID_ATTR_TYPE)
    LOGGER.info(f'limb_models: {limb_models}')
    if ignore_referenced:
        # return [_ for _ in limb_models if not cls.is_referenced(_)]
        return [_ for _ in limb_models if not is_referenced(f'{_}')]
    return limb_models


def get_limb_models_of_build_type(
        limb_type: str,
        side: str=None,
        increment: int=None,
        cached_limb_models: list=None,
        ignore_referenced: bool=None) -> List[MayaLimbModel]:
    """
    Return a list of PymelLimb instances with the given limb_type
    Args:
        limb_type (str, unicode): limb_type
        side (str, unicode): limbs side name
        increment (int, None): limbs increment (when more than one of the
                               same type)
        cached_limb_models (int, None): limbs increment (when more than one
                                        of the same type)
        ignore_referenced (bool):

    Returns (list): PymelLimb instances
    """
    if not cached_limb_models:
        limb_models = get_limb_models(ignore_referenced)

        auto_update = not cmds.ls('*.build_type')
        if auto_update:
            LOGGER.warning('auto_update is ACTIVE (may slow '
                           'significantly the display.)')
            # TODO - Remove Later (fix build_type)
            update_all_limb_models_with_build_type_attribute()

    else:
        limb_models = cached_limb_models

    limb_models_of_type = set()
    for limb_model in limb_models:
        # limb_label = cmds.getAttr(f'{limb_model}.otherType')
        build_type = cmds.getAttr(f'{limb_model}.build_type')
        if build_type == limb_type:
            if side is None and increment is None:
                # pymel limbs matches specified type
                limb_models_of_type.add(limb_model)
            else:
                pymel_side_name = limb_model.get_side_name()
                pymel_increment = limb_model.increment.get()
                if all([side,
                        increment,
                        pymel_side_name == side,
                        pymel_increment == increment]):
                    limb_models_of_type.add(limb_model)
                elif all([side,
                          not increment,
                          pymel_side_name == side]):
                    # pymel limbs matches specified type and side
                    limb_models_of_type.add(limb_model)
                elif all([not side,
                          increment,
                          pymel_increment == increment]):
                    # pymel limbs matches specified type and increment
                    limb_models_of_type.add(limb_model)
    return list(limb_models_of_type)


def matches_namespace(limb_model: MayaLimbModel,
                      sought_namespace: str) -> bool:
    if sought_namespace is None:
        return True
    name_parts = limb_model.split(':')
    namespaces = name_parts[:-1]
    namespace = ':'.join(namespaces)
    result = namespace == sought_namespace
    return result


def matches_label(limb_model: MayaLimbModel, sought_label: str) -> bool:
    if sought_label is None:
        return True
    label = cmds.getAttr(f'{limb_model}.{LimbAttribute.OTHER_TYPE}')
    result = label == sought_label
    return result


def matches_build_type(limb_model: MayaLimbModel,
                       sought_build_type: str) -> bool:
    if sought_build_type is None:
        return True
    build_type = cmds.getAttr(f'{limb_model}.{LimbAttribute.BUILD_TYPE}')
    result = build_type == sought_build_type
    return result


def matches_side(limb_model: MayaLimbModel, sought_side: str) -> bool:
    if sought_side is None:
        return True
    side = cmds.getAttr(f'{limb_model}.{LimbAttribute.SIDE}',
                        asString=True)  # enum specific argument
    result = side.lower() == sought_side.lower()
    LOGGER.info(f'limb_model: {limb_model}, matches sought_side: '
                f'{sought_side}: {result}')
    return result


def matches_increment(limb_model: MayaLimbModel, sought_increment: int) -> bool:
    if sought_increment is None:
        return True
    increment = cmds.getAttr(f'{limb_model}.{LimbAttribute.INCREMENT}')
    result = increment == sought_increment
    return result


@measure_elapsed_time
def filter_limb_models(limb_models: List[MayaLimbModel],
                       limb_label: str,
                       build_type: str,
                       side: str = None,
                       increment: int = None,
                       namespace: str = None) -> List[MayaLimbModel]:
    """
    Args:
        limb_models: list of limb_models
        limb_label: limb label
        build_type: build type
        side: limbs side name
        increment: limbs increment (when more than one of the same type)
        namespace: limbs namespace

    Returns:
        A list of MayaLimb instances with the given limb_type
    """
    LOGGER.info(f'Filtering {len(limb_models)} limb_models...')
    LOGGER.info(f'limb_label: {limb_label}')
    LOGGER.info(f'build_type: {build_type}')
    LOGGER.info(f'side: {side}')
    LOGGER.info(f'increment: {increment}')
    LOGGER.info(f'namespace: {namespace}')

    limbs_of_type = []
    for limb_model in limb_models:
        LOGGER.info(f'{get_(1)}limb_model: {limb_model}')
        if all([
            matches_label(limb_model, limb_label),
            matches_build_type(limb_model, build_type),
            matches_side(limb_model, side),
            matches_increment(limb_model, increment),
            matches_namespace(limb_model, namespace)]):
            LOGGER.info(f'{get_(2)}matches all!')
            limbs_of_type.append(limb_model)
        else:
            LOGGER.info(f'{get_(2)}does not match.')
    print_list(limbs_of_type, 'limbs_of_type')
    return limbs_of_type


def sort_limb_models(limb_models: List[MayaLimbModel]) -> List[MayaLimbModel]:
    """
    Sorts a list of Maya transforms by their hierarchy depth.
    Transforms with fewer ancestors (higher up in the hierarchy) appear
    first.
    Args:
        limb_models: list of MayaLimbModels

    Returns: sorted list of MayaLimbs based on their ascending global index
    """
    # Create a list of tuples (transform, depth)
    transform_depth_pairs = []
    for limb_model in limb_models:
        depth = get_hierarchy_depth(f'{limb_model}')
        global_index = cmds.getAttr(
                f'{limb_model}.{LimbAttribute.GLOBAL_INDEX}')
        transform_depth_pairs.append((limb_model, depth, global_index))

    # Sort based on the depth (the second element of the tuple)
    sorted_transforms = sorted(transform_depth_pairs,
                               key=lambda pair: (pair[1], pair[2]))

    # Return only the transforms (first element of each tuple) in sorted
    # order
    return [transform for transform, depth, index in sorted_transforms]


def get_root_limb_models(ignore_referenced: bool=True) -> List[MayaLimbModel]:
    return get_limb_models_of_build_type( PymonkEnum.ROOT, side=None,
                                          ignore_referenced=ignore_referenced)


def parent_limb_models(limb_model: MayaLimbModel, parent_model: MayaLimbModel):
    limb_model = f'{limb_model}'
    parent_model = f'{parent_model}'

    cmds.lockNode(limb_model, lock=False)
    cmds.lockNode(parent_model, lock=False)
    cmds.parent(limb_model, parent_model)
    cmds.lockNode(limb_model, lock=True)
    cmds.lockNode(parent_model, lock=True)


def get_parent_limb_model(
        limb_model: MayaLimbModel) -> Optional[MayaLimbModel]:

    check_type(limb_model, MayaLimbModel, 'model')

    parent_relatives = cmds.listRelatives(str(limb_model), type='transform',
                                          p=True)
    if parent_relatives:
        parent_limb_model = [parent for parent in parent_relatives if
                             is_limb_model(parent)]
        if len(parent_limb_model) == 1:
            return get_maya_limb_model(parent_limb_model[0])
        elif len(parent_limb_model) > 1:
            raise IndexError(f'Expected only one parent models for '
                             f'{limb_model}, got {parent_limb_model}.')

    # Return None explicitly if no valid parent models are found
    return None


def delete_root_limb_models() -> int:
    root_limb_models = get_root_limb_models(ignore_referenced=True)
    names = [f'{_}' for _ in root_limb_models]
    amount = cmds.ls(names)
    cmds.lockNode(names, lock=False)
    cmds.delete(names)

    remains = cmds.ls(names)
    post_amount = len(remains)
    if post_amount:
        raise RuntimeError(f'Could not delete {post_amount} limb_models:'
                           f' {remains}.')
    return amount


def make_sure_root_is_unique(is_root: bool, ignore_referenced: bool=False):
    """
    Check of required limb_models is of type root and if no other root
    exists.
    Args:
        is_root: True if trying to create a new root, or False otherwise
        ignore_referenced:

    Raises:
        ExistingRootError: if a root PymelLimb already exist in the scene.
    """
    existing_root_models = get_limb_models_of_build_type(
        PymonkEnum.ROOT, ignore_referenced=ignore_referenced)
    if is_root and existing_root_models:
        raise ExistingRootError('Only one single Asset Root can exist '
                                'in a scene.')


def is_limb_model(node_name: str):
    """
    Args:
        node_name: name of the node to identify as a limb models.

    Returns:
        True is given node is a MayaLimbModel and False otherwise.
    """
    if not cmds.objExists(node_name):
        raise NameError(f'Maya node {node_name} doest not exist.')
    attr = f'{node_name}.{ID_ATTR}'

    try:
        if cmds.getAttr(attr, type=True) == ID_ATTR_TYPE:
            return True
        else:
            return False
    except ValueError as e:
        return False


def get_limb_model_children(limb_model_name: str) -> List[str]:
    """
    Args:
        limb_model_name: Name of the limb_model to get children from.

    Returns:
        List of children limb_model names.
    """
    relatives = cmds.listRelatives(limb_model_name, type=ID_TYPE,
                               children=True) or []
    return relatives


def get_build_type_from_limb_model(limb_model: MayaLimbModel) -> str:
    return cmds.getAttr(f'{limb_model}.{LimbAttribute.BUILD_TYPE}')


def add_build_type_attribute_from_other_type(
        limb_model: MayaLimbModel) -> Optional[Attribute]:
    """
    Add missing build_type attribute based on otherType
    Args:
        limb_model: maya limb model node to add the attribute on.

    Returns:

    """
    model_attribute = LimbAttribute.BUILD_TYPE
    other_type_attr_name = f'{limb_model}.otherType'
    build_type_attr_name = f'{limb_model}.{model_attribute}'
    if cmds.objExists(build_type_attr_name):
        LOGGER.warning(f'{build_type_attr_name} already exists.')
        return None

    limb_label = cmds.getAttr(other_type_attr_name)

    build_type = get_build_type_from_limb_label(limb_label)
    build_type_custom_attribute = StringAttr(LimbAttribute.BUILD_TYPE,
                                             dv=build_type, lock=True)
    new_attr = add_model_attribute(f'{limb_model}',
                                   build_type_custom_attribute)

    LOGGER.info(f'Added {new_attr} with value: {new_attr.get()}')
    return new_attr


def get_value_from_limb_models_amount(items: List, adding: bool,
                                      i: int) -> int:
    if len(items) > 1 or adding:
        return i + 1
    else:
        return 0


def get_unique_label(limb_label, increment: int) -> str:
    increment = str(increment) if increment else ''
    return f'{limb_label}{increment}'


def update_limb_model_name(
        limb_model: MayaLimbModel) -> Optional[Tuple[str, MayaLimbModel]]:
    """
    Compute name based on increment attribute's value and sets self's
    name if any different.
    Returns:
        New name if renamed, else None
    """
    limb_model = f'{limb_model}'
    naming_convention_name = cmds.getAttr(
            f'{limb_model}.{LimbAttribute.NAMING_CONVENTION_NAME}')

    limb_label = cmds.getAttr(f'{limb_model}.{LimbAttribute.OTHER_TYPE}')
    increment = cmds.getAttr(f'{limb_model}.{LimbAttribute.INCREMENT}')
    unique_label = get_unique_label(limb_label=limb_label, increment=increment)

    side = cmds.getAttr(f'{limb_model}.{LimbAttribute.SIDE}')

    naming_convention = get_convention(naming_convention_name)

    new_name = naming_convention.get_name(core_name=unique_label,
            item_type=RiggingNodeType.LIMB, side=side, extra_part='')
    old_name = limb_model
    if old_name != new_name:
        # result = self.model.rename(new_name)
        cmds.lockNode(limb_model, lock=False)
        result = cmds.rename(limb_model, new_name)
        cmds.lockNode(result, lock=True)
        return old_name, result
    return None


def get_limb_model_length(limb_model: MayaLimbModel):
    return get_node_attribute_value(limb_model, LimbAttribute.LENGTH)


def get_limb_model_direction(limb_model: MayaLimbModel):
    return get_node_attribute_value(limb_model, LimbAttribute.DIRECTION)


def rename_existing_limb_models_of_same_type(limb_type: str,
                                             side: str,
                                             adding: bool=False) -> list:
    """
    Rename previously existing limb_models of the same type and side to
    avoid, based on their global_index to avoid situations like:
    left_arm_limbs =
        - [l_arm_limb, l_arm2_limb, l_arm3_limb, etc...]
        or
        - left_arm_limbs = [l_arm1_limb, l_arm4_limb, l_arm_5_limb, etc...]
    Args:
        limb_type: limbs type name
        side: side name
        adding: True to force increment even when only one of his type
        exists. Necessary when adding a second limb_models of particular
        type for the first time.

    Returns:
        a list of tuples (before and after renamed limb models)
    """
    renamed_limb_models = []
    for ordered_side in get_ordered_sides(side):
        limbs_models = get_limb_models()
        limbs_model_of_type = filter_limb_models(limb_models=limbs_models,
                                           limb_label=limb_type,
                                           build_type=limb_type,
                                           side=ordered_side)
        if limbs_model_of_type:
            sorted_limb_models_of_type = sort_limb_models(limbs_model_of_type)

            for i, limb_model in enumerate(sorted_limb_models_of_type):
                attribute = f'{limb_model}.{LimbAttribute.INCREMENT}'
                value = get_value_from_limb_models_amount(
                        sorted_limb_models_of_type, adding, i)
                cmds.lockNode(f'{limb_model}', lock=False)
                set_potentially_locked_attribute(attribute, value)
                cmds.lockNode(f'{limb_model}', lock=True)
                result = update_limb_model_name(limb_model)
                if result:
                    renamed_limb_models.append(result)
    return renamed_limb_models


def update_all_limb_models_with_build_type_attribute() -> int:
    """
    Get all non referenced limb_models from the scene and add a build_type
    attribute to them.
    Returns:
        Amount of limb_models updated.
    """
    limb_models = get_limb_models(ignore_referenced=True)
    for limb_model in limb_models:
        add_build_type_attribute_from_other_type(limb_model)
    return len(limb_models)


def get_non_limb_model_elements(elements_names: List[str]) -> List[str]:
    """
    Verify that no limb_model is among the element_names.
    If any, parent them to the world and remove them from the list of
    elements to delete.
    Args:
        elements_names:

    Returns:
        list of safely deletable nodes excluding limb_models.

    """
    return [_ for _ in elements_names if not is_limb_model(_)]


def root_model_is_valid(limb_model: MayaLimbModel):
    assert f'{limb_model}' == 'root_limb', (
        f'Expected limb.root equal to: \'root_limb\', got: {limb_model.root}.')


def get_foot_parent_limb_model(limb_model: MayaLimbModel):
    parent_pymel_limb = limb_model.getParent()
    parent_build_type = parent_pymel_limb.build_type.get()
    if parent_build_type != PymonkEnum.FOOT:
        raise LimbTypeError(f'expected a {PymonkEnum.FOOT} parent limbs, '
                            f'got {parent_pymel_limb} of type '
                            f'{parent_build_type}.')
    return parent_pymel_limb


def get_default_local_position(limb_model: MayaLimbModel,
                               limb_settings: LimbSettings) -> List[float]:
    """
    Returns:
        default 3D vector models local position calculated from:
        limb settings offset + parent_length * parent_direction
    """
    check_type(limb_model, MayaLimbModel)

    parent_model = get_parent_limb_model(limb_model)
    check_type(parent_model, MayaLimbModel)

    offset = limb_settings.offset  # offset comes from LimbSettings

    parent_len = 0
    parent_direction = [0, 0, 0]
    if parent_model:
        parent_len = get_limb_model_length(parent_model)
        parent_direction = get_limb_model_direction(parent_model)

    # get new child_pymel_limb position
    return [o + parent_len * pd for o, pd in zip(offset, parent_direction)]
