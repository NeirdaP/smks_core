from collections import OrderedDict

from maya import cmds

from smks_core.src.exceptions import RigModeError
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.naming_conventions.sides import SideName
from smks_core.src.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.src.maya.rigging.actor_config import ActorizeMode
from smks_core.src.pipe.config import MSH_GRP, RIG_ROOT_GRP
from smks_core.src.pymonk.core.enums.pymonk_enum import PymonkEnum
from smks_core.src.pymonk.core.exceptions.builders import UnexpectedChildError
from smks_core.src.pymonk.core.exceptions.limbs.guides import NoGuidesError
from smks_core.src.pymonk.core.limbs.limb_builder_manager import (
    LimbBuilderManager)
from smks_core.src.pymonk.core.maya.builders.builder_managers.tools import (
    get_builder_manager)
from smks_core.src.pymonk.core.maya.builders.enums import Category
from smks_core.src.maya.maths.constants import MIRROR_VECTOR
from smks_core.src.pymonk.core.maya.limb_part_tools.guide_joints.\
    guide_joint_attributes import restore_guide_joints_radius
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.xforms import(
    restore_guides_placement)
from smks_core.src.pymonk.core.maya.limb_part_tools.limb_recursive_decorators\
    import from_parent_to_children
from smks_core.src.pymonk.core.maya.limb_tools import (delete_limb,
                                                       get_child_limb_of_type)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.python.dicts import get_filtered_dict
from smks_core.src.python.json_tools import get_ordered_dict_from_file
from smks_core.src.python.maths.vectors.data_formats import Vector3
from smks_core.src.python.object_types import check_type


def build_limb(limb: MayaLimb, category: Category):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.build(limb)
    limb.progress.run_progress_handlers()


def unbuild_limb(limb: MayaLimb, category: Category):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    check_type(builder_manager, LimbBuilderManager, 'builder_manager')
    builder_manager.delete(limb)
    limb.progress.run_progress_handlers()


def mirror_limb(limb: MayaLimb, category: Category,
                from_side: SideName.LEFT,
                mirror_vector: Vector3 = MIRROR_VECTOR,
                custom_shapes: bool = False):
    builder_manager_type = get_builder_manager(category)
    builder_manager = builder_manager_type()
    builder_manager.mirror(limb, from_side=from_side,
                           mirror_vector=mirror_vector,
                           custom_shapes=custom_shapes)


@from_parent_to_children
def build_limb_recursively(limb: MayaLimb, category: Category):
    build_limb(limb, category)


@from_parent_to_children
def unbuild_limb_recursively(limb: MayaLimb, category: Category):
    unbuild_limb(limb, category)


def delete_limb_and_children(limb: MayaLimb):
    limb.progress.add_handlers(limb.progress.handlers)
    unbuild_limb_recursively(limb, Category.RIG)
    unbuild_limb_recursively(limb, Category.MOD)
    unbuild_limb_recursively(limb, Category.GUIDE)
    delete_limb(limb, recursive=True)


@from_parent_to_children
def mirror_limb_recursively(
        limb: MayaLimb, category: Category, from_side=SideName.LEFT,
        mirror_vector: Vector3 = MIRROR_VECTOR,
        custom_shapes: bool = False):
    mirror_limb(limb, category,
                from_side=from_side,
                mirror_vector=mirror_vector,
                custom_shapes=custom_shapes)


def set_asset_guides_dimensions(asset, height, size):
    fly_guide = asset.root.guides[2]
    fly_guide.ty.set(height * 0.66)

    # adapt size to a joint radius (half diameter) and add 10%
    radius = (size * .5) * 1.1

    for guide_jnt in asset.root.guide_joints:
        guide_jnt.radius.set(radius)

    try:
        LOGGER.info(f'Setting cog base guide position...')
        # cog = asset.root.children[0]
        cog = get_child_limb_of_type(asset.root, PymonkEnum.COG)

        cog_base_guide = cog.guides[0]
        LOGGER.info(f'cog_base_guide: {cog_base_guide}')
        cog_base_guide.ty.set(height * 0.5)
        cog.guide_joints[0].radius.set(radius * 1.1)

    except Exception as e:
        LOGGER.warning(f'{e}')


def build_all_guides_and_set_dimensions(asset, height, size):
    asset.build_all_guides()
    set_asset_guides_dimensions(asset, height, size)


def import_guides_placement_from_file(asset, file_path, selection=None):
    """
    Import guides placement from file
    """
    LOGGER.info(f'file_path: {file_path}')
    matrix_dict = get_ordered_dict_from_file(file_path)
    check_type(matrix_dict, (dict, OrderedDict))

    try:
        guides = asset.get_guides()
        guide_joints = asset.get_guide_joints()
    except NoGuidesError as e:
        raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                            f'importing guides placement data.')
    if selection:
        guides = [_ for _ in guides if _ in selection]
        guide_joints = [_ for _ in guide_joints if _ in selection]
        # reduce dict size for performances optimisation
        matrix_dict = get_filtered_dict(matrix_dict, guides + guide_joints)

    print_list(guides, 'guides')
    print_list(guide_joints, 'guide_joints')
    restore_guides_placement(guides, matrix_dict)
    restore_guide_joints_radius(guide_joints, matrix_dict)


def import_guide_joints_shape_from_file(asset, file_path, selection=None):
    LOGGER.info(f'file_path: {file_path}')
    shape_data = get_ordered_dict_from_file(file_path)
    check_type(shape_data, (dict, OrderedDict))

    try:
        guide_joints = asset.get_guide_joints()
    except NoGuidesError as e:
        raise NoGuidesError(f'{str(e)}.\nPlease build all guides before '
                            f'importing guides placement data.')
    if selection:
        guide_joints = [_ for _ in guide_joints if _ in selection]
        shape_data = get_filtered_dict(shape_data, guide_joints)

    set_items_shape_data(guide_joints, shape_data)


def delete_protected_groups():
    cmds.select(clear=True)
    groups = cmds.ls(MSH_GRP, PymonkEnum.LIMBS_GRP, RIG_ROOT_GRP)
    skipped = []
    for _ in groups:
        children = cmds.listRelatives(_, c=True, ad=True) or []
        for child in children:
            if child not in groups:
                LOGGER.warning(f'Expected empty group, got: {_} for '
                               f'{len(children)}: {children}. {_} will not be '
                               f'deleted.')
                skipped.append(_)
                continue
        LOGGER.info(f'Deleting: {_}...')
        cmds.delete(_)
