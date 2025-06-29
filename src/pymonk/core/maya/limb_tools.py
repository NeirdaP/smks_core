"""Collection of function that return MayaLimbs"""
from collections import OrderedDict
from typing import List, Tuple, Optional, Dict

# smks_core ------------------
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.maya.naming_conventions.sides import (get_mirror_side_name,
                                                         SideName,
                                                         MIRROR_SIDES)
from smks_core.src.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.src.maya.nodes.xforms.cmds import get_mirror_position

# Pymonk ------------------
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum

from smks_core.src.pymonk.core.exceptions.assets import (
    ExistingAssetStructureError)
from smks_core.src.pymonk.core.exceptions.builders import TooManyIkParentsError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    NoMirrorLimbModelError)
from smks_core.src.pymonk.core.exceptions.limbs.hierarchy import ParentingError
from smks_core.src.pymonk.core.exceptions.limbs.limb import (LimbCreationError,
                                                             NoMirrorLimbError,
                                                             TooManyLimbsError,
                                                             NoFootError)

from smks_core.src.pymonk.core.limbs.enums import BuildType
from smks_core.src.pymonk.core.limbs.limb import Limb

from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.core.limbs.settings.utils import (
    get_default_limb_settings, get_mirror_limb_settings, get_limb_settings)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_parent_limb)
from smks_core.src.pymonk.core.maya.limb_mirror_tools import (
    check_mirror_parent, limb_is_valid_for_mirror)
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model, get_parent_position)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

from smks_core.src.pymonk.core.maya.maya_limb_models.utils import (
    get_limb_model_from_limb_settings, filter_limb_models,
    get_mirror_limb_model, delete_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    get_children_limb_models, get_next_global_index)
from smks_core.src.pymonk.core.maya.maya_limb_models.get import get_limb_models

from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_hierarchy_tools\
    import parent_limb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_type_registry import (
    get_limb_type_from_build_type)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_root_limb import (
    MayaRootLimb)
from smks_core.src.python.maths.vectors.data_formats import Vector3, Vector2

from smks_core.src.python.object_types import check_type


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


def get_ik_parent(limb):
    recursive = False  # check only first parent

    spine_parent = get_ancestor_of_type(limb, PymonkEnum.SPINE,
                                        recursive=recursive)
    clavicle_parent = get_ancestor_of_type(limb, PymonkEnum.CLAVICLE,
                                           recursive=recursive)
    arm_parent = get_ancestor_of_type(limb, PymonkEnum.ARM,
                                      recursive=recursive)
    hip_parent = get_ancestor_of_type(limb, PymonkEnum.HIP,
                                      recursive=recursive)
    leg_parent = get_ancestor_of_type(limb, PymonkEnum.LEG,
                                      recursive=recursive)
    foot_parent = get_ancestor_of_type(limb, PymonkEnum.FOOT,
                                       recursive=recursive)
    toes_parent = get_ancestor_of_type(limb, PymonkEnum.TOES,
                                       recursive=recursive)

    if spine_parent:
        ik_parent = spine_parent
    elif clavicle_parent:
        ik_parent = clavicle_parent
    elif arm_parent:
        ik_parent = arm_parent
    elif hip_parent:
        ik_parent = hip_parent
    elif leg_parent:
        ik_parent = leg_parent
    elif foot_parent:
        ik_parent = foot_parent
    elif toes_parent:
        ik_parent = toes_parent
    else:
        # if no arm, leg or spine could be found, use the followers
        followers = get_limb_followers(limb)
        if not followers:
            return None
        if len(followers) > 1:
            raise TooManyIkParentsError('Expected a single ik parent, '
                                        f'got: {followers}')
        ik_parent = followers[0]
    return ik_parent


def get_stretchy_parent(limb):
    """
    Returns:
        Function that returns parent limbs that might be holding a
        stretchy behavior like an arm, a leg or a spine.
    """
    return get_ik_parent(limb)  # TODO Add stretch Attribute based filtering


def get_pelvis_limb() -> MayaLimb:
    build_type = PymonkEnum.PELVIS
    filtered_limb_models = filter_limb_models(build_type=build_type)
    amount = len(filtered_limb_models)
    if not amount == 1:
        raise TooManyLimbsError(f'Expected exactly 1 pelvis limb_model, got '
                                f'{amount}: {filtered_limb_models}.')

    return get_maya_limb_from_model(filtered_limb_models[0])


def set_follower_limbs_from_selection(selected_limbs: List[MayaLimb]):
    """
    Set each selected limb as a follower of the last limb selected.
    """
    if len(selected_limbs) < 2:
        raise ParentingError(f'Expected at least two limbs selected to '
                             f'perform set_follower, got {selected_limbs}.')
    leader = selected_limbs[-1]
    followers = selected_limbs[:-1]
    set_follower_limbs(followers, leader)


def set_follower_limbs(followers: List[MayaLimb], leader: MayaLimb):
    """
    Add all given follower limbs as followers of the leader limb.
    """
    for follower in followers:
        leader.add_follower(follower)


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


def get_child_limb_of_type(limb: MayaLimb, build_type: str=None,
                           limb_label: str=None, side: str=None,
                           increment: int=None, namespace: str=None):
    """
    Args:
        limb:
        build_type:
        limb_label:
        side:
        increment:
        namespace:

    Returns:
        A single child limb of type, if any

    Raises:
        ValueError: If more than 1 child matches specs.
    """
    children_limbs = get_children_limbs_of_type(limb=limb,
                                                build_type=build_type,
                                                limb_label=limb_label,
                                                side=side,
                                                increment=increment,
                                                namespace=namespace)
    if not children_limbs:
        return None

    amount = len(children_limbs)
    if amount > 1:
        raise ValueError(f'Expected exactly 1 cog limb, got: '
                         f'{children_limbs}')
    return children_limbs[0]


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


def _delete_model(limb: MayaLimb):
    """
    Unlock, then delete given pymel limbs.
    """
    LOGGER.info(f'Deleting {limb} model...')
    delete_limb_model(str(limb.model))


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
    if str(mirror_limb_model) == str(limb.model):
        LOGGER.info(f'Expected a mirror_limb_model from {limb.model}, '
                    f'got: {mirror_limb_model}')
        return None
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
                    mirror_vector: Vector3=MIRROR_VECTOR):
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
    original_model_str = str(original_limb.model)
    mirror_parent_str = str(mirror_parent.model)
    mirror_position = get_mirror_position(original_model_str,
                                          mirror_parent_str,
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


def get_or_create_mirror_limb(root: MayaRootLimb, limb: Limb,
                              mirror_vector: Vector3=MIRROR_VECTOR,
                              from_side: SideName=SideName.LEFT):
    """
    Get mirror side from limb and then get mirror_limb.
    Args:
        root:
        limb: Limb to mirror
        mirror_vector: vector to mirror across. Defaults to -X: (-1, 1, 1).
        from_side:

    Returns:

    """
    check_type(limb, Limb)

    LOGGER.info(f'mirror_vector: {mirror_vector}')
    LOGGER.info(f'from_side: {from_side}')

    if not limb_is_valid_for_mirror(limb, from_side):
        LOGGER.info(f'Limb: {limb} skipped.')
        return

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

            if mirror_limb.left_handed:
                LOGGER.warning(f'mirror_limb: {mirror_limb} is left handed '
                               f'and will not be symmetrized.')
            else:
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


def set_new_graph_position(limb_model: MayaLimbModel, position: Vector2):
    limb = get_maya_limb_from_model(limb_model)
    LOGGER.info(f'limb: {limb}')
    parent_position = get_parent_position(limb_model)
    LOGGER.info(f'parent_position: {parent_position}')
    offset = position.subtract(parent_position)
    LOGGER.info(f'offset: {offset}')
    limb.graph_position = Vector2(0, 0)
    LOGGER.info(f'limb.graph_position: {limb.graph_position}')
    limb.graph_offset = offset
    LOGGER.info(f'limb.graph_offset: {limb.graph_offset}')
