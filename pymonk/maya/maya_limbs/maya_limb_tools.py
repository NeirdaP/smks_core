from typing import List, Union, Optional

from pymel.core.nodetypes import Transform

from smks_core.logging import LOGGER
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (RootTypeError, NoMirrorLimbError,
                                         NoFootError, BuilderError,
                                         TooManyLimbsError, LimbCreationError)
from smks_core.pymonk.limbs.enums import BuildType
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import get_default_limb_settings
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    parent_limb_models, get_parent_limb_model,
    get_limb_model_from_limb_settings, get_build_type_from_limb_model,
    filter_limb_models)
from smks_core.pymonk.maya.maya_limb_models.get import get_limb_models
from smks_core.pymonk.maya.maya_limbs.maya_eye_limb import MayaEyeLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_build_type, get_limb_type_from_limb_model)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def parent_limb(limb: MayaLimb, parent: MayaLimb):
    parent_limb_models(limb.model, parent.model)


def create_maya_limb_from_limb_settings(
        limb_settings: LimbSettings, parent=None, position=None) -> MayaLimb:
    build_type = limb_settings.get_build_type()
    LOGGER.info(f'build_type: {build_type}')
    limb_model = get_limb_model_from_limb_settings(limb_settings=limb_settings,
                                                   build_type=build_type)
    LOGGER.info(f'limb_model: {limb_model}')

    limb_type = get_limb_type_from_build_type(build_type)
    if limb_type is None:
        limb_type = MayaLimb

    LOGGER.info(f'limb_type: {limb_type}')
    limb = limb_type(limb_model)
    limb.initialize(limb_settings)  # initialize limb from limb_settings

    limb_parent = get_parent_limb(limb)
    LOGGER.info(f'limb_parent: {limb_parent}')
    if parent:
        parent_limb_models(limb.model, parent.model)

    limb.attribute.set_model_position(position)

    return limb


def create_maya_limb(build_type: BuildType=None,
                     limb_label: str=None,
                     asset_name=None,
                     parent=None, position=None,
                     naming_convention_name: str=None) -> MayaLimb:
    LOGGER.info(f'asset_name: {asset_name}')

    LOGGER.info(f'build_type: {build_type}')
    if build_type:
        build_type = str(build_type.value)
        LOGGER.info(f'build_type: {build_type}')
        if limb_label is None:
            limb_settings = get_default_limb_settings(build_type)

            if asset_name:
                limb_settings.asset_name = asset_name

            if naming_convention_name:
                limb_settings.naming_convention_name = naming_convention_name
            limb = create_maya_limb_from_limb_settings(limb_settings,
                                                       parent=parent,
                                                       position=position)
            return limb
    settings = {label: value for label, value in (
        ('build_type', build_type), ('limb_label', limb_label),
        ('asset_name', asset_name), ('parent', parent), ('position', position),
        ('naming_convention_name', naming_convention_name))}
    raise LimbCreationError('Unable to create any MayaLimb from settings: '
                            f'{settings}')


# def get_maya_limb(
#         limb_model=None,
#         build_type: BuildType =None,
#         limb_label: str=None,
#         asset_name=None,
#         limb_settings: LimbSettings=None,
#         parent: MayaLimb=None,
#         position: Tuple[float, float, float]=None,
#         naming_convention_name: str=None) -> MayaLimb:
#     LOGGER.info(f'asset_name: {asset_name}')
#
#     LOGGER.info(f'build_type: {build_type}')
#     if build_type:
#         build_type = str(build_type.value)
#         LOGGER.info(f'build_type: {build_type}')
#         if limb_label is None:
#             limb_settings = get_default_limb_settings(build_type)
#
#     if build_type is None:
#         build_type = limb_settings.get_build_type()
#
#     if asset_name:
#         limb_settings.asset_name = asset_name
#
#     # limb_model = get_existing_limb_model(
#     #         limb_model=limb_model, build_type=build_type,
#     #         limb_settings=limb_settings,
#     #         naming_convention_name=naming_convention_name)
#     if limb_model:
#         if isinstance(limb_model, str):
#             limb_model = get_new_or_existing_limb_model(limb_model)
#     else:
#         limb_model = get_limb_model_from_limb_settings(
#                 limb_settings=limb_settings,
#                 build_type=build_type,
#                 naming_convention_name=naming_convention_name)
#
#     check_type(limb_model, MayaLimbModel)
#
#     LOGGER.info(f'build_type: {build_type}')
#
#     limb_type = get_limb_type_from_build_type(build_type)
#     if limb_type is None:
#         limb_type = MayaLimb
#
#     LOGGER.info(f'limb_type: {limb_type}')
#     limb = limb_type(limb_model)
#     check_type(limb, MayaLimb)
#
#     limb.initialize(limb_settings)  # initialize limb from limb_settings
#
#     check_type(limb.model, MayaLimbModel)
#
#     if parent:
#         try:
#             parent_limb(limb, parent)
#         except MayaLimbModelParentError as e:
#             LOGGER.warning(f'{e}')
#         check_type(limb.model, MayaLimbModel)
#         limb.attribute.set_model_position(position=position)
#
#     return limb


def get_maya_limb_from_model(
        limb_model: MayaLimbModel) -> Union[MayaRootLimb, MayaEyeLimb, MayaLimb]:
    build_type = get_build_type_from_limb_model(limb_model)
    limb_type = get_limb_type_from_build_type(build_type)
    if limb_type is None:
        limb_type = MayaLimb

    LOGGER.info(f'limb_type: {limb_type}')
    limb = limb_type(limb_model)
    return limb


def get_all_limbs(ignore_referenced: bool=None) -> List[MayaLimb]:
    maya_limb_models = get_limb_models(ignore_referenced=ignore_referenced)
    limbs = []
    for model in maya_limb_models:
        try:
            limb = MayaLimb(model)
            limbs.append(limb)
        except RootTypeError as e:
            limb = MayaRootLimb(model)
            limbs.append(limb)
    return limbs


def sort_limbs(limbs: List[MayaLimb]) -> list:
    """
    Sorts a list of Maya transforms by their hierarchy depth.
    Transforms with fewer ancestors (higher up in the hierarchy) appear
    first.
    Args:
        limbs: list of MayaLimbs

    Returns: sorted list of MayaLimbs based on their ascending global index
    """
    # Create a list of tuples (transform, depth)
    transform_depth_pairs = []
    for limb in limbs:
        depth = get_hierarchy_depth(f'{limb.model}')
        global_index = limb.global_index
        transform_depth_pairs.append((limb, depth, global_index))

    # Sort based on the depth (the second element of the tuple)
    sorted_transforms = sorted(transform_depth_pairs,
                               key=lambda pair: (pair[1], pair[2]))

    # Return only the transforms (first element of each tuple) in sorted
    # order
    return [transform for transform, depth, index in sorted_transforms]


def get_parent_limb(limb: MayaLimb) -> Optional[MayaLimb]:
    parent_model = get_parent_limb_model(limb.model)
    if parent_model is None:
        return None
    limb_type = get_limb_type_from_limb_model(parent_model)
    if limb_type is None:
        limb_type = MayaLimb

    parent_limb_instance = limb_type(parent_model)
    return parent_limb_instance


def is_followed_by(limb: MayaLimb, parent: MayaLimb) -> bool:
    """
    Args:
        limb: Limb instance
        parent: Limb instance

    Returns:
        True if limb follows self, or False.
    """
    return f'{limb.model}' in parent.follower_names


def limb_is_followed(limb) -> bool:
    parent = get_parent_limb(limb)
    if parent:
        return is_followed_by(limb, parent)
    return False


def get_edge_color(limb: MayaLimb) -> str:
    if limb_is_followed(limb):
        return PymonkEnum.YELLOW
    return PymonkEnum.GREY


def get_mirror_parent(limb) -> MayaLimb:
    """
    Args:

    Returns:
        Mirror PymelLimb with similar attribute settings but opposite side.
    """
    parent = get_parent_limb(limb)
    if parent.is_sided:
        try:
            return parent.get_mirror_limb()
        except NoMirrorLimbError as e:
            LOGGER.warning(str(e))
            return parent.get_mirror_limb(ignore_increment=True)
    else:
        return limb


def get_first_parent_limb_of_type(limb: MayaLimb, sought_type: str,
                                  recursive: bool=True) -> MayaLimb:
    """
    Return the first pymel_limbs instance of sought_type (assuming there
    is one.)
    Args:
        limb:
        sought_type: build type name.
        recursive: defaults to True.

    Returns:
        MayaLimb instance
    """
    if limb.build_type == sought_type:
        return limb
    if recursive:
        parent = get_parent_limb(limb)
        return get_first_parent_limb_of_type(parent, sought_type, recursive)


def recursively_get_root_limb(limb: MayaLimb) -> MayaRootLimb:
    """

    Args:
        limb:

    Returns:
        highest limbs of type root of the chain (Bottom-up method).
    """
    check_type(limb, MayaLimb, 'limb')
    if limb.is_root:
        assert get_parent_limb(limb) is None
        return MayaRootLimb(limb.model)
    parent = get_parent_limb(limb)
    return recursively_get_root_limb(parent)


def get_maya_limb_of_build_type(build_type: str):
    """
    Get the head limb through the filter_limb method, and returns its first
    fk anim controller.
    Args:
        build_type:

    Returns:

    """
    filtered_limb_models = filter_limb_models(build_type=build_type)
    amount = len(filtered_limb_models)
    if not amount == 1:
        raise TooManyLimbsError(f'Expected exactly 1 head limb, '
                                f'got {amount}: {filtered_limb_models}.')
    return MayaLimb(filtered_limb_models[0])


def get_foot_parent_limb(limb: MayaLimb, recursive=True) -> MayaLimb:
    """
    Recursively return the first foot limbs found from given pymel_limbs,
    up to every parent in the asset_structure.
    Args:
        limb:
        recursive:

    Returns:

    """
    if limb.is_root:
        raise NoFootError('Reached Root without finding any foot.')
    if limb.is_foot:
        return limb
    if recursive:
        parent = get_parent_limb(limb)
        return get_foot_parent_limb(parent, recursive)


def get_parent_ik_handle_nulls(limb: MayaLimb,
                               recursive: bool=None) -> List[Transform]:
    """
    Recursively return a list of ik_handle_nulls from given pymel_limbs,
    up to every parent that has at least one. Recursion stops at the
    first limbs that has none.
    Args:
        limb:
        recursive: Defaults to True.

    Returns:
        list of ik_handles for given PymelLimb of its parents, if any
    """
    if recursive is None:
        recursive = True

    ik_handle_nulls = []
    ik_handle_null = limb.ik_handle_null
    if not ik_handle_null:
        return ik_handle_nulls
    ik_handle_nulls.append(ik_handle_null)

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_handle_nulls = get_parent_ik_handle_nulls(parent, recursive)
        ik_handle_nulls.extend(parent_ik_handle_nulls)
    return ik_handle_nulls


def get_parent_last_ik_anims(limb: MayaLimb, recursive=None) -> list:
    """
    Recursively return a list of ik controllers, starting from given
    pymel_limbs, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb
        recursive: defaults to True

    Returns:
        list of last ik controllers
    """
    if recursive is None:
        recursive = True

    ik_anims = limb.ik_anims
    if not ik_anims:
        return ik_anims
    recursive_ik_anims = [limb.ik_anims[-1], ]

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_anims = get_parent_last_ik_anims(parent, recursive)
        if parent_ik_anims:
            recursive_ik_anims.extend(parent_ik_anims)
    return recursive_ik_anims


def get_parent_last_ik_root_null(limb: MayaLimb,
                                 recursive: bool=None) -> List[Transform]:
    """
    Recursively return a list of ik root nulls, starting from given
    limb, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb
        recursive: defaults to True.

    Returns:
        list of last ik root nulls
    """
    if recursive is None:
        recursive = True
    ik_root_null = limb.ik_root_null
    if not ik_root_null:
        return []

    parent = get_parent_limb(limb)
    ik_root_nulls = [ik_root_null, ]
    if parent:
        parent_ik_root_nulls = get_parent_last_ik_root_null(parent, recursive)
        if parent_ik_root_nulls:
            ik_root_nulls.extend(parent_ik_root_nulls)
    return ik_root_nulls


def get_ik_offset_null(limb: MayaLimb, recursive: bool=None) -> Transform:
    """
    Recursively return the first ik_offset null found from given
    pymel_limbs, up to every parent.
    Args:
        limb:
        recursive: defaults to True.

    Returns:
        List of ik_handles for given PymelLimb of its parents, if any.
    """
    if recursive is None:
        recursive = True
    ik_offset_null = limb.ik_offset_null
    if limb.is_root and not ik_offset_null:
        raise BuilderError('Reached the root without finding any '
                           'ik_offset_null.')
    if ik_offset_null:
        return ik_offset_null
    if recursive:
        parent = get_parent_limb(limb)
        return get_ik_offset_null(parent, recursive)


def get_parent_last_ik_offset_null(limb: MayaLimb, recursive=None) -> list:
    """
    Recursively return a list of ik controllers, starting from given
    pymel_limbs, all the way up to the root of the hierarchy. Recursion
    stops at the first limbs that has none.
    Args:
        limb:
        recursive: defaults to True.

    Returns:
        List of last ik root nulls.

    """
    if recursive is None:
        recursive = True

    ik_offset_null = limb.ik_offset_null
    if not ik_offset_null:
        return ik_offset_null
    ik_offset_nulls = [ik_offset_null, ]

    parent = get_parent_limb(limb)
    if parent and recursive:
        parent_ik_offset_nulls = get_parent_last_ik_offset_null(parent,
                                                                recursive)
        if parent_ik_offset_nulls:
            ik_offset_nulls.extend(parent_ik_offset_nulls)
    return ik_offset_nulls


def get_label_connected_item(limb: MayaLimb, label_attribute: str,
                             recursive: bool=None) -> Transform:
    """
    Recursively return the first element that is connected to given
    pymel_limbs label attribute, starting from given pymel_limbs,
    up to every parent limbs.
    Args:
        limb:
        label_attribute: label attribute name
        recursive: defaults to True.

    Returns:
        Node connected to given label attribute if any.

    """
    if recursive is None:
        recursive = True

    # element = self.get_element(label_attribute)
    element = limb.elements.get_single(label_attribute)
    if element:
        return element
    if recursive:
        parent = get_parent_limb(limb)
        return get_label_connected_item(parent, label_attribute, recursive)

def recursive_get_space_switch_leaders(
        limb, exceptions=(PymonkEnum.HIP, PymonkEnum.CLAVICLE, PymonkEnum.ARM,
                          PymonkEnum.LEG)) -> Union[list, tuple]:
    """
    Returns all the elements we need for a constraint switch (parent
    controllers + World) through a recursive method.
    Args:
        limb:
        exceptions:

    Returns:
        List of leaders
    """
    if limb.is_root:
        leaders_list = limb.fk_anims
        leaders_list.reverse()
        leaders_list.append('World')
        return leaders_list
    else:
        leaders_list = list()
        if limb.type not in exceptions:
            leaders_list.append(limb.fk_anims[-1])
        leaders_list.extend(recursive_get_space_switch_leaders(
            limb.parent, exceptions=exceptions))
    return leaders_list


def get_pelvis_limb() -> MayaLimb:
    build_type = PymonkEnum.PELVIS
    filtered_limb_models = filter_limb_models(build_type=build_type)
    amount = len(filtered_limb_models)
    if not amount == 1:
        raise TooManyLimbsError(f'Expected exactly 1 pelvis limb_model, got '
                                f'{amount}: {filtered_limb_models}.')

    return MayaLimb(filtered_limb_models[0])
