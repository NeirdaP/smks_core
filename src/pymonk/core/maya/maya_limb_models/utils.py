from typing import List, Any, Optional

from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.report import Report
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.linguistics.naming_conventions.sides import (get_ordered_sides,
                                                                get_mirror_side_name)
from smks_core.src.maya.naming_conventions.utils import get_convention
from smks_core.src.maya.nodes.attributes.connections import (
    get_output_connections_from_attribute)

from smks_core.src.maya.nodes.attributes.utils import (
    set_potentially_locked_attribute, disconnect_potentially_locked_attrs)
from smks_core.src.maya.nodes.attributes.checks import check_attribute
from smks_core.src.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.src.maya.references.api import (is_referenced,
                                               unparent_referenced_relatives)
from smks_core.src.maya.pymel_scene import get_selected_joints

from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.exceptions.builders import NotDeletedError
from smks_core.src.pymonk.core.exceptions.limbs.limb import LimbTypeError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    GlobalIndexError, NoMirrorLimbModelError, MirrorLimbModelAmountError,
    TooManyLimbModelsError)
from smks_core.src.pymonk.core.exceptions.limbs.root import ExistingRootError
from smks_core.src.pymonk.core.maya.maya_limb_models.constants import ID_TYPE
from smks_core.src.pymonk.core.maya.maya_limb_models.naming import (
    update_limb_model_name)
from smks_core.src.pymonk.core.limbs.settings.limb_settings import LimbSettings
from smks_core.src.pymonk.core.limbs.settings.utils import (
    get_default_limb_settings)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.get import (
    get_new_or_existing_limb_model, get_limb_models, is_limb_model,
    get_maya_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.core.maya.maya_limb_models.attributes import (
    _add_build_type_attribute_from_other_type, matches_namespace,
    matches_label, matches_build_type, matches_side, matches_increment,
    get_limb_model_length, get_limb_model_direction, check_valid_increment)
from smks_core.src.pymonk.core.maya.maya_limb_models.hierarchy import (
    get_parent_limb_model)
from smks_core.src.pymonk.core.maya.maya_limb_models.updater import (
    MayaLimbModelUpdater)
from smks_core.src.python.dicts import print_dict
from smks_core.src.python.object_types import check_type


# region Public Functions
def check_limb_models(limb_models: List[str]):
    """
    Args:
        limb_models: List of limb models.

    Raises:
        PymonkException: if any item in limb_models list is not a limb model.
    """
    for item in limb_models:
        if not is_limb_model(item):
            raise PymonkException(f'Expected a MayaLimbModel, got: {item}')


def update_limb_models():
    """
    Run a check and a convert action on every pymel limbs in the scene
    """
    limb_models = get_limb_models(ignore_referenced=True)
    LOGGER.info(f'Updating {len(limb_models)} limb models...')
    report = Report('update', item_type='limb models',
                          max_count=len(limb_models))
    for limb_model in limb_models:
        updater = MayaLimbModelUpdater(limb_model)
        updater.run()
    report.print_final_report()


def get_selected_limb_models():
    return [_ for _ in get_selected_joints() if is_limb_model(str(_))]


def get_selected_limb_model_names():
    return [str(_) for _ in get_selected_joints(ordered_selection=True)
            if is_limb_model(str(_))]


def get_limb_models_of_build_type(
        limb_type: str,
        side: str=None,
        increment: int=None,
        cached_limb_models: list=None,
        ignore_referenced: bool=False) -> List[MayaLimbModel]:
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


def get_related_limb_model(limb_part_node: str) -> Optional[MayaLimbModel]:
    """
    Args:
        limb_part_node: node supposedly connected to a limb.

    Returns:
        Related limb name

    Raises:
        TooManyLimbsError: if more than one related limb is identified
    """
    connections = cmds.listConnections(
            f'{limb_part_node}.{LimbAttribute.LIMB_PART_TYPE}',
            s=True, d=False, type=ID_TYPE)

    related_limbs = set(connections)  # get a single one of each
    if not related_limbs:
        return None

    amount = len(related_limbs)
    if amount == 1:
        related_limb = list(related_limbs)[0]
        return get_maya_limb_model(related_limb)

    raise TooManyLimbModelsError(f'Expected exactly one related limb, got '
                                 f'{amount}: {related_limbs}')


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


def rename_existing_limb_models_of_same_label_and_type(
        limb_label: str, build_type: str, side: str,
        adding: bool = False) -> list:
    """
    Rename previously existing limb_models of the same type and side to
    avoid, based on their global_index to avoid situations like:
    left_arm_limbs =
        - [l_arm_limb, l_arm2_limb, l_arm3_limb, etc...]
        or
        - left_arm_limbs = [l_arm1_limb, l_arm4_limb, l_arm_5_limb, etc...]
    Args:
        limb_label: limb label (Any, spine, arm)
        build_type: limbs type name (custom, spine, arm)
        side: side name
        adding: True to force increment even when only one of his type
        exists. Necessary when adding a second limb_model of particular type
        for the first time.

    Returns:
        a list of tuples (before and after renamed limb models)
    """
    rename_table = {}
    renamed_limb_models = []
    for ordered_side in get_ordered_sides(side):
        limb_models = filter_limb_models(build_type=build_type,
                                         limb_label=limb_label,
                                         side=ordered_side)
        if limb_models:
            sorted_limb_models_of_type = sort_limb_models(limb_models)

            for i, limb_model in enumerate(sorted_limb_models_of_type):
                attribute = f'{limb_model}.{LimbAttribute.INCREMENT}'
                value = get_value_from_limb_models_amount(
                        sorted_limb_models_of_type, adding, i)
                cmds.lockNode(f'{limb_model}', lock=False)
                set_potentially_locked_attribute(attribute, value)
                cmds.lockNode(f'{limb_model}', lock=True)
                limb_model_name = f'{limb_model}'
                result = update_limb_model_name(limb_model)
                if result:
                    renamed_limb_models.append(result)
                    rename_table[limb_model_name] = result

    print_dict(rename_table, 'renamed limb_models', separator='->')
    return renamed_limb_models


def get_limb_model(limb_settings: LimbSettings=None,
                   limb_label: str=None,
                   force_create: bool=False,
                   ignore_referenced: bool=False) -> MayaLimbModel:
    """
    Return a MayaLimbModel from a given name, whether it exists or not.
    If it exists, return an instance of the LimbLoc PymelNode, and if
    not, create one and return it.
    Args:
        limb_settings: Limb settings instance
        limb_label: label of the desired limb_model (arm, leg, spine, yolo...)
        force_create: Set to True if you want to force the creation of a new
        MayaLimbModel.
        ignore_referenced:

    Returns:
        New or already existing LimbLoc Pymel instance.
    """
    check_type(limb_settings, LimbSettings)  # check limb_settings

    if limb_label is None:
        limb_label = limb_settings.get_limb_label()  # get default limb_label.
    check_type(limb_label, str, 'limb_label')  # check limb_label

    side = limb_settings.side
    check_type(side, str)  # check side

    build_type = limb_settings.get_build_type()

    rename_existing_limb_models_of_same_label_and_type(limb_label, build_type,
                                                       side=side, adding=True)

    # override settings increment with next available increment for
    # this limb_type and side
    limb_settings.increment = _get_limb_type_next_increment(limb_label, side)

    is_root = limb_label == PymonkEnum.ROOT
    if get_limb_models(ignore_referenced=ignore_referenced):
        _make_sure_root_is_unique(is_root, ignore_referenced=ignore_referenced)
    if force_create:
        limb_model = None
    else:
        # Build limb_models name
        naming_convention = get_convention(
                limb_settings.naming_convention_name)
        LOGGER.info(f'RigDagType.LIMB: {RigDagType.LIMB}')
        limb_model_name = naming_convention.get_name(core_name=limb_label,
                                                     item_type=RigDagType.LIMB,
                                                     side=side, extra_part='')
        LOGGER.info(f'limb_model_name: {limb_model_name}')
        limb_model = get_new_or_existing_limb_model(limb_model_name)
        # parent_limb_model = get_parent_limb_model(limb_model)  # Remove?

        rename_existing_limb_models_of_same_label_and_type(limb_label,
                                                           build_type, side)
    return limb_model


def create_limb_model(limb_settings: LimbSettings,
                      limb_label: str=None) -> MayaLimbModel:
    """
    Args:
        limb_settings: required limbs settings
        limb_label: specify a specific limb_label CustomLimbs (optional).

    Returns:
        a limbs instance of the required limb_type

    Raises:
        TypeError: if limb_settings argument is not of type LimbSetting
        GlobalIndexError: if limb_settings.global_index is None
    """
    check_type(limb_settings, LimbSettings, 'limb_settings')

    global_index = limb_settings.global_index
    if global_index is None:
        raise GlobalIndexError('Expected limb_settings with a specified '
                               'global_index. Please set the '
                               'limb_settings.global_index property first.')

    # Get a new limb_models
    limb_model = get_limb_model(limb_settings=limb_settings,
                                limb_label=limb_label)
    check_type(limb_model, MayaLimbModel, 'model')
    return limb_model


def get_limb_model_from_limb_settings(limb_settings: LimbSettings=None,
                                      build_type: str=None) -> MayaLimbModel:
    """
    Create new MayaLimbModel instance from LimbSettings or limb_type.
    Args:
        limb_settings: LimbSettings instance.
        build_type: limb type name

    Returns:

    """
    if limb_settings:
        check_type(limb_settings, LimbSettings, 'limb_settings')
    elif build_type:
        check_type(build_type, str, 'build_type')
        limb_settings = get_default_limb_settings(build_type)
    else:
        raise ValueError('Expected either limb_settings or limb_type, '
                         f'got: {limb_settings, build_type}.')
    model = create_limb_model(limb_settings)

    return model


# @measure_elapsed_time
def filter_limb_models(limb_models: List[MayaLimbModel]=None,
                       build_type: str=None,
                       limb_label: str=None,
                       side: str=None,
                       increment: int=None,
                       namespace: str=None) -> List[MayaLimbModel]:
    """
    Args:
        limb_models: list of limb_models. all limb models are used if None.
        limb_label: limb label
        build_type: build type
        side: limbs side name
        increment: limbs increment (when more than one of the same type)
        namespace: limbs namespace

    Returns:
        A list of MayaLimb instances with the given limb_type
    """

    if limb_models is None:
        limb_models = get_limb_models()  # use all limb models by default.

    if not increment is None:
        check_valid_increment(increment)

    filtered_limb_models = []
    for limb_model in limb_models:
        if matches_label(limb_model, limb_label)\
            and matches_build_type(limb_model, build_type)\
            and matches_side(limb_model, side)\
            and matches_increment(limb_model, increment)\
            and matches_namespace(limb_model, namespace):
            filtered_limb_models.append(limb_model)
    return filtered_limb_models


def get_mirror_limb_models(limb_label, build_type, side,
                           ignore_increment: bool=None,
                           increment: int=None,
                           namespace: str=None) -> List[MayaLimbModel]:
    """

    Args:
        limb_label:
        build_type:
        side:
        ignore_increment:
        increment:
        namespace:

    Returns:
        Existing limb model
    """

    mirror_side_name = get_mirror_side_name(side)
    LOGGER.info(f'mirror_side_name: {mirror_side_name}')

    if ignore_increment:
        increment = None  # disable increment
    else:
        check_valid_increment(increment)

    LOGGER.info(f'increment: {increment}')

    mirror_limb_models = filter_limb_models(limb_label=limb_label,
                                            build_type=build_type,
                                            side=mirror_side_name,
                                            increment=increment,
                                            namespace=namespace)
    LOGGER.info(f'mirror_limb_models: {mirror_limb_models}')
    return mirror_limb_models


def get_mirror_limb_model(limb_label: str,
                          build_type: str,
                          side: str,
                          ignore_increment: bool,
                          increment: int,
                          namespace: str) -> MayaLimbModel:
    """
    Args:
        limb_label:
        build_type:
        side:
        ignore_increment:
        increment:
        namespace:

    Returns:
        Existing mirror limb model
    """
    if not increment is None:
        check_valid_increment(increment)

    mirror_limb_models = get_mirror_limb_models(limb_label, build_type, side,
                                                ignore_increment, increment,
                                                namespace)

    args = (f'limb_label: {limb_label}, build_type: {build_type}, side: '
            f'{side}, ignore_increment: {ignore_increment}, increment: '
            f'{increment}, namespace: {namespace}')
    if not mirror_limb_models:
        raise NoMirrorLimbModelError(f'Could not find any mirror limb from '
                                f'{args}.')
    if len(mirror_limb_models) > 1:
        raise MirrorLimbModelAmountError(f'Expected only 1 mirror limb, got '
                                         f'{len(mirror_limb_models)}: '
                                         f'{mirror_limb_models}.')
    return mirror_limb_models[0]


def get_root_limb_models(ignore_referenced: bool=True) -> List[MayaLimbModel]:
    return get_limb_models_of_build_type(PymonkEnum.ROOT, side=None,
                                         ignore_referenced=ignore_referenced)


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


def delete_limb_model(model: str):
    LOGGER.info(f'Deleting model: {model}...')
    cmds.select(clear=True)
    cmds.lockNode(model, lock=False)
    cmds.delete(model)
    if cmds.objExists(model):
        cmds.lockNode(model, lock=True)
        for relative in cmds.listRelatives(model, c=True) or []:
            LOGGER.warning(f'{relative}')
        raise NotDeletedError(f'Cannot delete \'{model}\' as it has locked or '
                              f'read-only children.')


def get_value_from_limb_models_amount(items: List, adding: bool,
                                      i: int) -> int:
    if len(items) > 1 or adding:
        return i + 1
    else:
        return 0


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

    offset = limb_settings.offset  # offset comes from LimbSettings

    parent_len = 0
    parent_direction = [0, 0, 0]

    parent_model = get_parent_limb_model(limb_model)
    if parent_model:
        check_type(parent_model, MayaLimbModel)
        parent_len = get_limb_model_length(parent_model)
        parent_direction = get_limb_model_direction(parent_model)

    # get new child_pymel_limb position
    return [o + parent_len * pd for o, pd in zip(offset, parent_direction)]


def disconnect_connected_elements(attribute: str) -> List[str]:
    """
    Disconnect nodes that are connected to a limb_model attribute.
    Args:
        attribute: name of the limb_model attribute.

    Returns:

    """
    try:
        check_attribute(attribute)
    except AttributeError as e:
        return []

    # connected_elements = get_connected_elements(attribute)
    output_connections = get_output_connections_from_attribute(attribute)
    connected_elements = []
    for source, destination in output_connections:
        source_node, attribute_name = source.split('.')
        source_limb_model = unlock_and_return_if_limb_model(source_node)

        dest_node, attribute_name = destination.split('.')
        dest_limb_model = unlock_and_return_if_limb_model(dest_node)

        disconnect_potentially_locked_attrs(source, destination)

        # re-lock limb models.
        [cmds.lockNode(limb_model, lock=False)
         for limb_model in (source_limb_model, dest_limb_model) if limb_model]

        connected_elements.append(dest_node)
    return connected_elements


def unlock_and_return_if_limb_model(element: Any):
    """
    Unlock element if it is a limb_model and return it.
    Args:
        element:

    Returns:
        element if it is a limb_model, or None.

    """
    if is_limb_model(element):
        cmds.lockNode(element, lock=False)
        return element
    return None


def delete_elements_by_name(elements_names: List[str]):
    if not elements_names:
        return 0

    non_limb_model_elements = get_non_limb_model_elements(elements_names)

    # make sure that no referenced node are children of the elements to be
    # deleted.
    elements_to_delete = []
    for element in non_limb_model_elements:
        if is_referenced(element):
            LOGGER.warning(f'element: {element} is referenced and will be '
                           f'ignored.')
            continue

        # make sure the none of the elements to delete have referenced
        # relatives that might prevent from deleting them.
        unparent_referenced_relatives(element)

        elements_to_delete.append(element)

    if elements_to_delete:
        # unlock all descendant nodes
        all_descendants = cmds.listRelatives(elements_to_delete,
                                              fullPath=True, ad=True) or []
        if all_descendants:
            cmds.lockNode(all_descendants, lock=False)
        cmds.lockNode(elements_to_delete, lock=False)

        # safely delete elements and all of their children.
        cmds.delete(elements_to_delete)
# endregion


# region Private Functions
def _make_sure_root_is_unique(is_root: bool, ignore_referenced: bool=False):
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


def _get_limb_type_next_increment(limb_label: str, side: str=None) -> int:
    """
    Return the increment to create a new LimbModel of given limb_type to
    avoid name clashes.
    Args:
        limb_label: Pymonk limbs type
        side: Pymonk side name

    Returns:
        increment value
    """
    limb_models_of_type = get_limb_models_of_build_type(limb_label, side=side,
                                                        increment=None)
    if limb_models_of_type:
        return len(limb_models_of_type) + 1
    return 0


def _update_all_limb_models_with_build_type_attribute() -> int:
    """
    Get all non referenced limb_models from the scene and add a build_type
    attribute to them.
    Returns:
        Amount of limb_models updated.
    """
    limb_models = get_limb_models(ignore_referenced=True)
    for limb_model in limb_models:
        _add_build_type_attribute_from_other_type(limb_model)
    return len(limb_models)
# endregion