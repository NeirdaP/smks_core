from collections import OrderedDict
from typing import List, Union, Tuple, Optional, Dict

# pymel ------------------
import pymel.core as pm
from pymel.core.nodetypes import Transform

# smks_core ------------------
from smks_core.logging import LOGGER, get_
from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     SideName, MIRROR_SIDES)
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.maya.nodes.xforms.cmds import get_mirror_position
from smks_core.maya.rigging.constraint_switches import WORLD_PARENT

# Pymonk ------------------
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions.assets import ExistingAssetStructureError
from smks_core.pymonk.exceptions.builders import NotDeletedError, BuilderError
from smks_core.pymonk.exceptions.limb_models import NoMirrorLimbModelError
from smks_core.pymonk.exceptions.limbs.limb import (LimbCreationError,
                                                    NoMirrorLimbError,
                                                    TooManyLimbsError,
                                                    NoFootError)

from smks_core.pymonk.limbs.enums import BuildType

from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.limbs.settings.tools import (get_default_limb_settings,
                                                   get_mirror_limb_settings,
                                                   get_limb_settings)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.maya.limb_hierarchy_tools import (get_children_limbs,
                                                        get_parent_limb)
from smks_core.pymonk.maya.limb_mirror_tools import check_mirror_parent
from smks_core.pymonk.maya.limb_type_tools import get_maya_limb_from_model

from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_model_from_limb_settings, filter_limb_models,
    get_mirror_limb_model, get_related_limb_model)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_hierarchy import (
    get_children_limb_models, get_next_global_index)
from smks_core.pymonk.maya.maya_limb_models.get import get_limb_models

from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.pymonk.maya.maya_limbs.maya_limb_hierarchy_tools import (
    parent_limb)
from smks_core.pymonk.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_build_type, get_limb_type_from_limb_model)
from smks_core.pymonk.maya.maya_limbs.maya_root_limb import MayaRootLimb
from smks_core.python.object_types import check_type


def create_maya_limb_from_limb_settings(limb_settings: LimbSettings,
                                        parent: MayaLimb=None,
                                        position=None) -> MayaLimb:
    build_type = limb_settings.get_build_type()
    limb_model = get_limb_model_from_limb_settings(limb_settings=limb_settings,
                                                   build_type=build_type)

    limb_type = get_limb_type_from_build_type(build_type)
    if limb_type is None:
        limb_type = MayaLimb

    limb = limb_type(limb_model)
    limb.initialize(limb_settings)  # initialize limb from limb_settings

    if parent:
        parent_limb(limb, parent)

    limb.attribute.set_model_position(position)

    return limb


def create_maya_limb(build_type: BuildType=None,
                     limb_label: str=None,
                     asset_name=None,
                     parent=None, position=None,
                     naming_convention_name: str=None) -> MayaLimb:
    if build_type:
        build_type = str(build_type.value)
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


def get_all_limbs(ignore_referenced: bool=None) -> List[MayaLimb]:
    return [get_maya_limb_from_model(_)
            for _ in get_limb_models(ignore_referenced)]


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


def add_child_limb(root_model_name: str, parent: MayaLimb,
                   limb_settings: LimbSettings=None,
                   position: Tuple[float, float,float]=None,
                   naming_convention_name: Optional[str]=None) -> MayaLimb:
    """
    Store the next available global index value inside given
    limb_settings and add a new child limb to the given parent
    Args:
        root_model_name: root_model name
        parent: MayaLimb
        limb_settings:
        position:
        naming_convention_name:

    Returns:
        Newly created MayaLimb instance.
    """
    limb_settings.global_index = get_next_global_index(root_model_name)
    if naming_convention_name:
        limb_settings.naming_convention_name = naming_convention_name

    LOGGER.info(f'parent: {parent}')
    LOGGER.info(f'position: {position}')
    limb = create_maya_limb_from_limb_settings(limb_settings, parent,
                                               position)
    limb.progress.run_progress_handlers()
    return limb


def get_mirror_parent(limb: MayaLimb):
    """
    Args:

    Returns:
        Mirror PymelLimb with similar attribute settings but opposite side.
    """
    parent = get_parent_limb(limb)
    if parent is None:
        return None

    if not parent.is_sided:
        LOGGER.info(f'parent: {parent} is not sided. Returning it.')
        return parent

    try:
        return get_mirror_limb(parent)
    except NoMirrorLimbError as e:
        LOGGER.warning(str(e))
        return get_mirror_limb_with_any_increment(parent)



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
    return get_maya_limb_from_model(filtered_limb_models[0])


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


def get_fingers_anim(limb: MayaLimb, recursive=True):
    fingers_anim = limb.fingers_anim
    if fingers_anim:
        return fingers_anim

    parent = get_parent_limb(limb)
    if parent:
        return get_fingers_anim(parent, recursive=recursive)
    return None


def get_ancestor_of_type(limb, limb_type, recursive=False):
    """
    Retrieve the first parent of the current limb with a specific type.

    Parameters:
    - limb_type (str): The type of limb to search for in the parent
                       hierarchy.
    - recursive (bool, optional): If True, recursively search through
                                  ancestors. Defaults to False.

    Returns:
    - Limb or None: The first parent with the specified limb type, or None
                    if not found.

    Note:
    If the current limb is the root, the method returns None since the root
    has no parent.

    Example:
    ```
    # Assuming limb is an instance of Limb class
    parent_arm = limb.get_parent_of_type("arm")
    ```

    """
    if limb.is_root:
        return None

    parent = get_parent_limb(limb)
    if parent.type == limb_type:
        return parent

    if recursive:
        return get_ancestor_of_type(parent, limb_type, recursive)
    return None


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


def get_parent_last_ik_offset_null(limb: MayaLimb,
                                   recursive=None) -> Transform:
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


def recursive_get_space_switch_leaders(limb: MayaLimb,
                                       exceptions=None) -> Union[list, tuple]:
    """
    Returns all the elements we need for a constraint switch (parent
    controllers + World) through a recursive method.
    Args:
        limb:
        exceptions:

    Returns:
        List of leaders
    """
    if exceptions is None:
        exceptions = (PymonkEnum.HIP, PymonkEnum.LEG,
                      PymonkEnum.CLAVICLE, PymonkEnum.ARM)

    if limb.is_root:
        leaders_list = limb.fk_anims
        leaders_list.reverse()
        leaders_list.append(WORLD_PARENT)
        return leaders_list
    else:
        leaders_list = list()
        if limb.type not in exceptions:
            leaders_list.append(limb.fk_anims[-1])
        parent = get_parent_limb(limb)
        leaders_list.extend(recursive_get_space_switch_leaders(
                parent, exceptions=exceptions))
    return leaders_list


def get_pelvis_limb() -> MayaLimb:
    build_type = PymonkEnum.PELVIS
    filtered_limb_models = filter_limb_models(build_type=build_type)
    amount = len(filtered_limb_models)
    if not amount == 1:
        raise TooManyLimbsError(f'Expected exactly 1 pelvis limb_model, got '
                                f'{amount}: {filtered_limb_models}.')

    return get_maya_limb_from_model(filtered_limb_models[0])


def get_limb_followers(limb: MayaLimb):
    return [get_maya_limb_from_model(_) for _ in limb.follower_models]


def get_limb_leader(limb: MayaLimb):
    leader_model = limb.leader_model
    if not leader_model:
        return None
    return get_maya_limb_from_model(leader_model)


def get_children_limbs_of_type(limb: MayaLimb, build_type: str=None,
                               limb_label: str=None, side: str=None,
                               increment: int=None, namespace: str=None):
    children_limb_models = get_children_limb_models(limb.model)
    filtered_limb_models = filter_limb_models(limb_models=children_limb_models,
                                              build_type=build_type,
                                              limb_label=limb_label,
                                              side=side,
                                              increment=increment,
                                              namespace=namespace)
    return [get_maya_limb_from_model(_) for _ in
            limb.children_maya_limb_models]


def delete_children(limb, recursive: bool=None):
    if recursive is None:
        recursive = False

    LOGGER.info(f'Deleting {limb} children...')
    for child in get_children_limbs(limb):
        LOGGER.info(f'- child: {child}')
        # child.delete(recursive=recursive)
        delete_limb(child, recursive=recursive)


def _delete_limb_children(limb, recursive: bool=None):
    """
    Recursively delete children limbs
    Args:
        limb: limb to delete children from.
        recursive: Set to True to delete every child limb of limb before
        itself. Defaults to False.

    Returns:

    """
    if recursive is None:
        recursive = False

    if recursive:
        delete_children(limb, recursive)  # delete children first


def _delete_model(limb):
    """
    Unlock, then delete given pymel limbs.
    """
    model = limb.model
    LOGGER.info(f'Deleting {limb} model: {model}...')
    pm.select(clear=True)
    pm.lockNode(model, lock=False)
    pm.delete(model)
    if pm.objExists(model):
        pm.lockNode(model, lock=True)
        for relative in pm.listRelatives(model, c=True):
            LOGGER.warning(f'{relative}')
        raise NotDeletedError(f'Cannot delete \'{model}\' as it has locked or '
                              f'read-only children.')


def delete_limb(limb, recursive: bool=None):
    """
    Delete current limb.
    Args:
        limb:
        recursive: Set to True to recursively delete children limbs first.

    Returns:
        None
    """
    _delete_limb_children(limb, recursive)
    if not limb.is_root:
        _delete_model(limb)
    # self.progress.run_progress_handlers()


def delete_limbs(limbs):
    """
    Sort the limb through their global index and then reverts the order
    to get a deletable list where children are deleted before their
    parent to minimize the risks of raising an exception.
    Args:
        limbs:

    Returns:

    """
    sorted_limbs = sort_limbs(limbs)
    sorted_limbs.reverse()
    deleted_limbs = []
    for limb in sorted_limbs:
        limb_name = limb.sided_unique_label
        delete_limb(limb)
        LOGGER.info(f'{get_(1)}Deleted {limb_name}.')
        deleted_limbs.append(limb_name)
    LOGGER.info(f'Deleted {len(deleted_limbs)} limbs.')


def get_mirror_limb(limb: MayaLimb):
    """
    Return a limb with the same type and increment as self, but the
    opposite side. If given MayaLimb is center sided, returns None.
    Args:
        limb:

    Returns:
        mirror pymel limb instance.

    Raises:
        NoMirrorLimbError: if no mirror LimbModel could be found.
        IndexError: if more than 1 mirror LimbModel has been found.
    """
    LOGGER.info(f'Getting mirror_limb from: {limb}...')
    mirror_limb_model = get_mirror_limb_model(limb_label=limb.limb_label,
                                              build_type=limb.build_type,
                                              side=limb.side,
                                              ignore_increment=False,
                                              increment=limb.increment,
                                              namespace=limb.namespace)
    return get_maya_limb_from_model(mirror_limb_model)


def get_mirror_limb_with_any_increment(limb: MayaLimb):
    mirror_limb_model = get_mirror_limb_model(limb_label=limb.limb_label,
                                              build_type=limb.build_type,
                                              side=limb.side,
                                              ignore_increment=True,
                                              increment=None,
                                              namespace=limb.namespace)
    return get_maya_limb_from_model(mirror_limb_model)


def check_mirror_limb(original_limb, new_mirror_limb):
    LOGGER.info('Check if original_limb now has a mirror_limb identical '
                'to new_mirror_limb')

    LOGGER.info(f'original_limb: {original_limb}')
    LOGGER.info(f'new_mirror_limb: {new_mirror_limb}')

    mirror_limb = get_mirror_limb_with_any_increment(original_limb)
    mirror_limb_model = f'{mirror_limb.model}'
    new_mirror_limb_model = f'{new_mirror_limb.model}'

    if mirror_limb_model != new_mirror_limb_model:
        raise RuntimeError(f'Expected new_mirror_limb: {new_mirror_limb}, '
                           f'got: {mirror_limb}.')


def check_mirrored_vector(child_limb: MayaLimb, mirror_child_limb,
                           attribute):
    """
    Check if a mirrored vector matches the expected mirror image.

    Args:
        child_limb (Limb): The original limb or object.
        mirror_child_limb (Limb): The mirrored limb or object to compare
        with.
        attribute (str): The name of the attribute representing the vector.

    Raises:
        ValueError: If the mirrored vector doesn't match the expected
        mirror image.

    The method compares the vector of the 'child_limb' with the expected
    mirrored vector
    and raises a ValueError if they are not equal.

    Example:
    If 'child_limb.get_attribute_value(attribute)' returns (1, 2, 3), then
    'mirror_child_limb.get_attribute_value(attribute)' should return
    (-1, -2, -3).
    If not, a ValueError is raised with a descriptive error message.

    Args:
        child_limb (Limb): The original limb or object.
        mirror_child_limb (Limb): The mirrored limb or object to compare
        with.
        attribute (str): The name of the attribute representing the vector.

    Raises:
        ValueError: If the mirrored vector doesn't match the expected
        mirror image.
    """
    source_vector = child_limb.attribute.get_value(attribute)
    mirror_vector = mirror_child_limb.attribute.get_value(attribute)
    expected_vector = tuple([-1 * _ for _ in source_vector])
    if mirror_vector != expected_vector:
        raise ValueError(f'Expected mirror {attribute} {expected_vector} '
                         f'from {source_vector}, got {mirror_vector}.')


def check_mirrored_aim_vector(child_limb, mirror_child_limb):
    check_mirrored_vector(child_limb, mirror_child_limb,
                          LimbAttribute.AIM_VECTOR)


def check_mirrored_up_vector(child_limb, mirror_child_limb):
    check_mirrored_vector(child_limb, mirror_child_limb,
                          LimbAttribute.UP_VECTOR)


def add_mirror_limb(root: MayaRootLimb, original_limb: MayaLimb,
                    mirror_side: SideName, mirror_parent: MayaLimb=None,
                    mirror_vector: Tuple[int, int, int]=None):
    """
    Identify a mirror parent from given original_limb and add a new mirror
    child to it with same settings as original_limb, but a mirrored side
    and position.
    Args:
        root:
        original_limb:
        mirror_side: mirror side name (str)
        mirror_parent:
        mirror_vector: mirror vector to compute mirror position (tuple,
        list)

    Returns:

    """
    if mirror_vector is None:
        mirror_vector = -1, 1, 1

    LOGGER.info('Adding mirror limb...')
    LOGGER.info(f'root: {root}')
    LOGGER.info(f'original_limb: {original_limb}')
    LOGGER.info(f'mirror_side: {mirror_side}')
    LOGGER.info(f'mirror_parent: {mirror_parent}')
    LOGGER.info(f'mirror_vector: {mirror_vector}')
    check_mirror_parent(mirror_parent, mirror_side)

    # mirror settings
    limb_settings = original_limb.settings
    mirror_settings = get_mirror_limb_settings(limb_settings, mirror_side)
    mirror_settings.global_index = get_next_global_index()

    # mirror position
    mirror_position = get_mirror_position(item=original_limb.model,
                                          parent=mirror_parent.model,
                                          mirror_vector=mirror_vector)
    # mirror child
    # new_mirror_child = self.structure.add_child_limb(mirror_parent,
    #         mirror_settings, position=mirror_position)

    new_mirror_child = add_child_limb(root_model_name=root.model.name(),
                                      parent=mirror_parent,
                                      position=mirror_position,
                                      limb_settings=mirror_settings)

    # check mirror child
    check_mirror_limb(original_limb, new_mirror_child)

    return new_mirror_child


def get_or_create_mirror_limb(root: MayaRootLimb, limb: MayaLimb,
                              mirror_vector: Tuple[int, int, int]=None):
    """
    Get mirror side from limb and then get mirror_limb.
    Args:
        root:
        limb: Limb to mirror
        mirror_vector: vector to mirror across. Defaults to -X: (-1, 1, 1).

    Returns:

    """
    check_type(limb, MayaLimb)

    if mirror_vector is None:
        mirror_vector = (-1, 1, 1)
    LOGGER.info(f'mirror_vector: {mirror_vector}')

    parent = get_mirror_parent(limb)
    if parent:
        if f'{parent.model}' == f'{limb.model}':
            raise NameError('Expected a different parent than limb, '
                            f'got: mirror parent {parent} from limb: {limb}.')

    side = limb.side
    LOGGER.info(f'side: {side}')
    if side in MIRROR_SIDES:
        mirror_side = get_mirror_side_name(side)
        LOGGER.info(f'mirror_side: {mirror_side}')
        if mirror_side:
            try:
                # try to get an already existing mirror limb
                mirror_limb = get_mirror_limb(limb)
                LOGGER.info('Found an already existing mirror_limb: '
                            f'{mirror_limb}.')
            except NoMirrorLimbModelError:
                # add new mirror limb.
                mirror_limb = add_mirror_limb(root, original_limb=limb,
                                              mirror_side=mirror_side,
                                              mirror_parent=parent,
                                              mirror_vector=mirror_vector)
                LOGGER.info('Added a new  mirror_limb: {mirror_limb}.')
            LOGGER.info(f'mirror_limb: {mirror_limb}')

            LOGGER.info(f'symmetrizing mirror_limb...')
            mirror_limb.symmetries(limb)
            check_mirrored_aim_vector(limb, mirror_limb)
            check_mirrored_up_vector(limb, mirror_limb)
            return mirror_limb

def add_recursive_children_limbs(root_model_name: str, limb: MayaLimb,
                                 hierarchy_dict: Dict):
    """
    Recursively add children based on given children_structure_dict of
    child_limb_types.
    Args:
        root_model_name:
        hierarchy_dict: dict describing each children limb_type as a
        key, and a list of dict for grand children
        {'child_type': [{'grand_child_type': []}]}
        limb:

    Raises:
        ExistingAssetStructureError: if limb has children.
        TypeError: if :
            - given children_structure_dict is not a dict
            - child_limb_type key of children_structure_dict is not a
            string
            - grand_children_dicts_list value of children_structure_dict is
            not a list.
    """
    children_key = PymonkEnum.CHILDREN_KEY
    # parent = get_parent_limb(limb)

    children = get_children_limbs(limb)
    if children:
        raise ExistingAssetStructureError(
                f'Asset structures can only be applied to a single root '
                f'limb. Current limb {limb} already has '
                f'{len(children)} limbs. Please delete them all '
                f'before applying asset structure to a limb.')
    check_type(hierarchy_dict, (dict, OrderedDict),
               'hierarchy_dict')
    children_limbs_list = hierarchy_dict.get(children_key)
    side = hierarchy_dict.get('side')

    if not isinstance(children_limbs_list, list):
        raise TypeError(f'Expected a children_limbs_list of type {list}, '
                        f'got {type(children_limbs_list)}.')

    for child_structure_dict in children_limbs_list:
        if not isinstance(child_structure_dict, dict):
            raise TypeError(f'Expected a child_structure_dict of type'
                            f' {dict}, got {type(child_structure_dict)}.')
        for child_limb_type, child_limb_dict in child_structure_dict.items():
            limb_creation_dict = child_limb_dict.copy()
            limb_creation_dict.pop(children_key)

            child_limb_settings = get_limb_settings(child_limb_type)
            LOGGER.info(f'child_limb_settings.get_build_type(): '
                        f'{child_limb_settings.get_build_type()}')
            child_limb_settings.set_config(limb_creation_dict)
            LOGGER.info(f'child_limb_settings.get_build_type(): '
                        f'{child_limb_settings.get_build_type()}')

            # child = self.add_child_limb(limb, child_limb_settings)

            child = add_child_limb(root_model_name=root_model_name,
                                   parent=limb,
                                   limb_settings=child_limb_settings)
            # method recursively runs itself
            add_recursive_children_limbs(root_model_name, child,
                                         child_limb_dict)


def get_switch_anim_recursive(limb: MayaLimb,
                              return_limb: bool=False) -> Optional[Transform]:
    """

    Args:
        limb:
        return_limb: set to True if you want to return the first
        pymel_limbs with a switch_anim instead of the switch_anim itself.

    Returns:
        item connected into given pymel_limbs's switch_anim,
        or recursively returns parent limbs' switch_anim.
    """
    switch_anim = limb.get_single(LimbAttribute.SWITCH_ANIM)
    # switch_anim = self.switch_anim  # TODO - change inheritance order?

    if limb.is_root:
        assert not switch_anim
        return None
    if switch_anim:
        return limb if return_limb else switch_anim
    parent = get_parent_limb(limb)
    return get_switch_anim_recursive(parent, return_limb=return_limb)


def get_related_limb(limb_part_node: str) -> Optional[MayaLimb]:
    """

    Args:
        limb_part_node: node supposedly connected to a limb.

    Returns:
        Related limb name

    Raises:
        TooManyLimbsError: if more than one related limb is identified

    """

    related_limb_model = get_related_limb_model(limb_part_node)
    limb_type = get_limb_type_from_limb_model(related_limb_model)
    return limb_type(related_limb_model)
