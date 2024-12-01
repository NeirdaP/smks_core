from collections import OrderedDict
from typing import List

import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.maya.nodes.dag.hierarchy import get_hierarchy_depth
from smks_core.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.rigging.script_curve import get_curve_scripts

from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     get_ordered_sides)
from smks_core.maya.pymel.virtual_instances.get import (
    get_virtual_instance_from_name)

from smks_core.maya.naming_conventions.enums import RiggingNodeType

from smks_core.maya.nodes.xforms.pymel import (get_world_matrix,
                                               set_world_matrix)
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension
from smks_core.pymonk.limbs.settings.tools import get_limb_settings
from smks_core.pymonk.maya.maya_limb import MayaLimb

from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.maya_limb_model_tools import (
    get_limb_models, update_all_limb_models_with_build_type_attribute)
from smks_core.pymonk.maya.maya_limb_tools import filter_limbs
from smks_core.pymonk.maya.maya_root_limb import MayaRootLimb
from smks_core.pymonk.maya.tools import get_maya_limb_model_from_name
from smks_core.python.dicts import print_dict
from smks_core.python.math_tools import get_symmetric_value, get_signed_value
from smks_core.python.object_types import check_type

from smks_core.python.time import measure_elapsed_time

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import (NoMirrorLimbError,
                                         ExistingRootError, FollowerError,
                                         FollowerCycleError, NoGuidesError,
                                         BaseGuideError, GlobalIndexError)


from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings

from smks_core.pymonk.settings.graph_settings import get_units_from_pixels


class MayaLimbModelManager(object):
    _RIG_NODE_TYPE = RiggingNodeType.LIMB
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY


    @classmethod
    def sort_limbs(cls, limbs: List[MayaLimb]) -> list:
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
            global_index = limb.attribute.global_index
            transform_depth_pairs.append((limb, depth, global_index))

        # Sort based on the depth (the second element of the tuple)
        sorted_transforms = sorted(transform_depth_pairs,
                                   key=lambda pair: (pair[1], pair[2]))

        # Return only the transforms (first element of each tuple) in sorted
        # order
        return [transform for transform, depth, index in sorted_transforms]

    def __init__(self):
        super().__init__()

    def get_limb_model_from_limb_settings(
            self, limb_settings: LimbSettings=None, build_type: str=None,
            naming_convention_name: str=DEFAULT_NAMING_CONVENTION_NAME):
        """
        Create new MayaLimbModel instance from LimbSettings or limb_type.
        Args:
            limb_settings: LimbSettings instance.
            build_type: limb type name
            naming_convention_name:

        Returns:

        """
        if limb_settings:
            check_type(limb_settings, LimbSettings, 'limb_settings')
        elif build_type:
            check_type(build_type, str, 'build_type')
            limb_settings = get_limb_settings(build_type)
        else:
            raise ValueError('Expected either limb_settings of limb_type, '
                             f'got: {limb_settings, build_type}.')

        if naming_convention_name:
            check_type(naming_convention_name, str, 'naming_convention_name')
        limb_settings.naming_convention_name = naming_convention_name
        model = self.create_limb_model(limb_settings)
        check_type(model, MayaLimbModel, 'model')
        return model

    def get_limb_model(self, model: MayaLimbModel=None,
                 limb_type: str=None,
                 limb_settings: LimbSettings=None,
                 parent=None,
                 position=None,
                 naming_convention_name: str=DEFAULT_NAMING_CONVENTION_NAME):
        if model:
            if isinstance(model, str):
                model = get_maya_limb_model_from_name(name=model)
            check_type(model, MayaLimbModel, 'model')
        else:
            self.get_limb_model_from_limb_settings(
                    limb_settings=limb_settings, limb_type=limb_type,
                    naming_convention_name=naming_convention_name)
        if parent:
            self.set_parent(parent)
            self.limb.attribute.set_model_position(position=position)
        return model

    @classmethod
    def get_limb_models_of_build_type(
            cls,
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

    @classmethod
    def _get_limb_type_next_increment(cls, limb_label: str,
                                      side: str=None) -> int:
        """
        Return the increment to create a new LimbModel of given limb_type to
        avoid name clashes.
        Args:
            limb_label: Pymonk limbs type
            side: Pymonk side name

        Returns:
            increment value
        """
        limb_models_of_type = cls.get_limb_models_of_build_type(limb_label,
                                                                side=side,
                                                                increment=None)
        if limb_models_of_type:
            return len(limb_models_of_type) + 1
        return 0

    @classmethod
    def get_new_or_existing_limb_model(cls, limb_model_name) -> MayaLimbModel:
        check_type(limb_model_name, str, 'limb_model_name')
        return get_virtual_instance_from_name(limb_model_name, MayaLimbModel)

    def _make_sure_root_is_unique(self, is_root: bool,
                                  ignore_referenced: bool=False):
        """
        Check of required limb_models is of type root and if no other root
        exists.
        Args:
            is_root: True if trying to create a new root, or False otherwise
            ignore_referenced:

        Raises:
            ExistingRootError: if a root PymelLimb already exist in the scene.
        """
        existing_root_models = self.get_limb_models_of_build_type(
            PymonkEnum.ROOT, ignore_referenced=ignore_referenced)
        if is_root and existing_root_models:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

    def _get_limb_model(self,
                        limb_label: str,
                        limb_settings: LimbSettings=None,
                        force_create: bool=False,
                        ignore_referenced: bool=False) -> MayaLimbModel:
        """
        Return a MayaLimbModel from a given name, whether it exists or not.
        If it exists, return an instance of the LimbLoc PymelNode, and if
        not, create one and return it.
        Args:
            limb_label: label of the desired limb_model (arm, leg, spine, ...)
            limb_settings: Limb settings instance
            force_create: Set to True if you want to force the creation of a
        new PymelLimb
            ignore_referenced:

        Returns:
            New or already existing LimbLoc Pymel instance.
        """
        check_type(limb_label, str, 'limb_label')

        ls = limb_settings
        if not isinstance(ls, LimbSettings):
            raise TypeError(f'Expected settings inheriting from {LimbSettings}'
                            f', got: {type(ls)} inheriting from {super(ls)}.')
        naming_convention = get_convention(ls.naming_convention_name)
        side = ls.side
        self.rename_existing_limb_models_of_same_type(limb_label, side,
                                                      adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        ls.increment = self._get_limb_type_next_increment(
                limb_label=limb_label, side=side)

        is_root = limb_label == PymonkEnum.ROOT
        if get_limb_models(ignore_referenced=ignore_referenced):
            self._make_sure_root_is_unique(is_root,
                                           ignore_referenced=ignore_referenced)

        if force_create:
            limb_model = None
        else:
            # Build limb_models name
            limb_model_name = naming_convention.get_name(
                    core_name=limb_label,
                    item_type=RiggingNodeType.LIMB,
                    side=side,
                    extra_part='')
            LOGGER.info(f'ls.get_limb_label(): {ls.get_limb_label()}')
            LOGGER.info(f'ls.get_build_type(): {ls.get_build_type()}')
            limb_model = self.get_new_or_existing_limb_model(limb_model_name)
            # limb_settings.initialize(limb_model)

            initializer = ls.get_initializer()
            limb = MayaLimb(limb_model)
            if limb.is_root:
                limb = MayaRootLimb(limb_model)
            initializer(limb, ls)
            self.rename_existing_limb_models_of_same_type(limb_label, side)
        return limb_model

    def rename_existing_limb_models_of_same_type(self, limb_type: str,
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
            limbs_of_type = filter_limbs(limb_label=limb_type,
                                         build_type=limb_type,
                                         side=ordered_side)
            if limbs_of_type:
                sorted_limbs_of_type = self.sort_limbs(limbs_of_type)
                for i, limb in enumerate(sorted_limbs_of_type):
                    if len(sorted_limbs_of_type) > 1 or adding:
                        limb.increment = i + 1
                    else:
                        limb.increment = 0
                    result = limb.update_model_name()
                    if result:
                        renamed_limb_models.append(result)
        return renamed_limb_models

    def create_limb_model(self, limb_settings: LimbSettings) -> MayaLimbModel:
        """
        Args:
            limb_settings: required limbs settings

        Returns:
            a limbs instance of the required limb_type

        Raises:
            TypeError: if limb_settings argument is not of type LimbSetting
            GlobalIndexError: if limb_settings.global_index is None
        """
        ls = limb_settings
        check_type(ls, LimbSettings, 'ls')
        global_index = ls.global_index
        limb_label = ls.get_limb_label()
        LOGGER.info(f'global_index: {global_index}')
        LOGGER.info(f'limb_label: {limb_label}')

        if global_index is None:
            raise GlobalIndexError(
                    'Expected limb_settings with a specified global_index. '
                    'Please set the limb_settings.global_index property first.'
            )

        # Get a new limb_models
        return self._get_limb_model(limb_label, limb_settings=ls)

    @unlock_model
    def set_parent(self, parent):
        check_type(self.model, MayaLimbModel, 'self.model')
        return self.model.setParent(parent.model)


    @property
    def is_sided(self):
        return self.model.side.get() in (1, 2)

    @property
    def config(self):
        config_dict = {}
        for attr_name in AttributeRegistry.LIMB_SETTINGS:
            try:
                value = self.get_attribute_value(attr_name)
                if attr_name in (AttributeRegistry.GRAPH_POSITION, AttributeRegistry.GRAPH_OFFSET):
                    config_dict[attr_name] = get_units_from_pixels(value)
                else:
                    config_dict[attr_name] = value
            except pm.MayaAttributeError:
                continue
        config_dict[AttributeRegistry.RADIUS] = self.radius
        return config_dict

    def get_mirror_limb(self, ignore_increment: bool=False):
        """
        Return a limb with the same type and increment as self, but the
        opposite side. If given pymel limbs is center sided, returns None.
        Args:
            ignore_increment: True if increment should match of False.

        Returns:
            mirror pymel limb instance.
        Raises:
            NoMirrorLimbError: if no mirror LimbModel could be found.
            IndexError: if more than 1 mirror LimbModel has been found.
        """
        LOGGER.info(f'Getting mirror_limb from: {self}...')
        kwargs = {'limb_label': self.limb.attribute.limb_label,
                  'build_type': self.limb.attribute.build_type,
                  'side': get_mirror_side_name(self.limb.attribute.side),
                  'increment': None if ignore_increment else
                  self.limb.attribute.increment,
                  'namespace': self.namespace}
        print_dict(kwargs, 'kwargs')
        mirror_limbs = self.filter_limbs(**kwargs)
        LOGGER.info(f'mirror_limbs: {mirror_limbs}')
        if not mirror_limbs:
            raise NoMirrorLimbError(f'Could not find any mirror limb from '
                                    f'{self}.')
        if len(mirror_limbs) > 1:
            raise IndexError(f'Expected only 1 mirror limb, got '
                             f'{len(mirror_limbs)}')
        mirror_child = mirror_limbs[0]
        LOGGER.info(f'mirror_child: {mirror_child}...')
        return mirror_child


    def get_mirror_parent(self):
        """
        Get a mirror PymelLimb with similar attribute settings but opposite
        side.
        :return: mirror PymelLimb with a different side
        :rtype: PymelLimb
        """
        if self.is_sided:
            try:
                return self.get_mirror_limb()
            except NoMirrorLimbError as e:
                LOGGER.warning(str(e))
                return self.get_mirror_limb(ignore_increment=True)
        else:
            return self

    def symmetries(self, mirror_limb, mirror_vector=(-1, 1, 1)):
        """
        Set self SYMMETRIC_ATTRIBUTES values the same as given pymel_limbs, but
        negated through the mirror_vector.
        :param mirror_limb: symmetries self's attributes from given mirror_limb
        :type mirror_limb: MayaLimb
        :param mirror_vector: mirror vector to negate coordinates from.
        Default is: (-1, 1, 1).
        :type mirror_vector: tuple, list
        """
        for attr_list, method, kwargs in [
            (AttributeRegistry.SYMMETRIC_ATTRIBUTES, get_symmetric_value,
             {'mirror_vector': mirror_vector}),
            (AttributeRegistry.SIGNED_ATTRIBUTES, get_signed_value, {})]:
            for attr in attr_list:
                source_value = mirror_limb.get_attribute_value(attr)
                kwargs['source_value'] = source_value
                destination_value = method(**kwargs)
                try:
                    # self.model.set_locked_attribute(attr, destination_value)
                    self.set_attribute(attr, destination_value)
                except RuntimeError as e:
                    LOGGER.warning(str(e))

    @unlock_model
    def add_follower(self, follower):
        """
        Args:
            follower:

        Returns:

        Raises:
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        if follower.model in self.limb.elements.follower_models:
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        elif self.model in follower.follower_models:
            raise FollowerCycleError(f'Limb {self} is already a follower of '
                                     f'{follower}.')
        self.connect_multi_element(
                follower.model, AttributeRegistry.FOLLOWERS,
                element_plug_attribute_name=AttributeRegistry.FOLLOWER_PLUG)

    def get_guides_matrix(self, recursive=False):
        """
        Retrieve a dictionary containing world matrices or joint radii for
        guides and guide joints.

        Args:
            recursive (bool, optional): If True, include matrices for child
            elements recursively.
                                         Defaults to False.

        Returns:
            OrderedDict: A dictionary where keys are guide or guide_joint names
                         , and values are corresponding world matrices or joint
                         radii.

        Example:
            The method can be called like this:
            result = instance_of_class.get_guides_matrix(recursive=True)
            print(result)
            {'guide1': matrix1, 'guide2': matrix2, 'joint1': radius1, 'joint2':
            radius2}
        """
        matrices_dict = OrderedDict()
        try:
            guides = self.get_guides_for_placement()
            for guide in guides:
                if guide:
                    LOGGER.info(f'Getting world matrix from guide {guide}...')
                    matrices_dict[guide.name()] = get_world_matrix(guide)
                    LOGGER.info(f'    matrices_dict[guide.name()]: '
                                f'{matrices_dict[guide.name()]}')
            for guide_joint in self.guide_joints:
                # if guide_joint:
                LOGGER.info(f'Getting radius from guide_joint {guide_joint}'
                            f'...')
                matrices_dict[guide_joint.name()] = get_joint_radius(
                        guide_joint)
        except BaseGuideError as e:
            LOGGER.warning(str(e))

        if recursive:
            for child in self.children:
                matrices_dict.update(child.get_guides_matrix(
                    recursive=recursive))

        return matrices_dict

    def get_guide_joints_shape_data(self, recursive=False):
        shapes_dict = get_curve_scripts(self.guide_joints)
        if recursive:
            for child in self.children:
                shapes_dict.update(child.get_guide_joints_shape_data(
                    recursive=recursive))

        return shapes_dict

    def get_anims_shape_data(self, recursive=False):
        shapes_dict = get_curve_scripts(self.anims)
        if recursive:
            for child in self.children:
                shapes_dict.update(child.get_anims_shape_data(
                    recursive=recursive))

        return shapes_dict

    def set_guide_joints_shape_data(self, shape_data_dict, recursive=False):
        set_items_shape_data(self.guide_joints, shape_data_dict)
        if recursive:
            for child in self.children:
                child.set_guide_joints_shape_data(shape_data_dict,
                                                  recursive=recursive)

    def set_anims_shape_data(self, shape_data_dict, recursive=False):
        set_items_shape_data(self.anims, shape_data_dict)
        if recursive:
            for child in self.children:
                child.set_anims_shape_data(shape_data_dict,
                                           recursive=recursive)

    def _restore_guides_placement(self, matrix_dict):
        for guide in self.get_guides_for_placement():
            if guide:
                matrix = matrix_dict.get(guide.name())
                if matrix:
                    set_world_matrix(guide, matrix)

    def _restore_guide_joints_radius(self, matrix_dict):
        for jnt in self.guide_joints:
            radius = matrix_dict.get(jnt.name())
            if radius:
                jnt.radius.set(radius)

    def set_guides_matrix(self, matrix_dict, recursive=False):
        """
        Set the placement matrices and joint radii for guides and guide joints
        based on the provided dictionary.

        Args:
            matrix_dict (dict or OrderedDict): A dictionary where keys are
            guide or guide_joint names,
                                               and values are corresponding
                                               world matrices or joint radii.
            recursive (bool, optional): If True, apply matrices to child
            elements recursively.
                                         Defaults to False.

        Raises:
            TypeError: If matrix_dict is not a dictionary or an ordered
            dictionary.

        Example:
            The method can be called like this:
            matrix_data = {'guide1': matrix1, 'guide2': matrix2,
            'joint1': radius1, 'joint2': radius2}
            instance_of_class.set_guides_matrix(matrix_data, recursive=True)
        """
        if not isinstance(matrix_dict, (dict, OrderedDict)):
            raise TypeError(f'Expected a matrix_dict of type'
                            f' {(dict, OrderedDict)}, got {type(matrix_dict)}')
        if not self.guides:
            raise NoGuidesError(f'{self} has no guides.')
        self._restore_guides_placement(matrix_dict)
        self._restore_guide_joints_radius(matrix_dict)
        if recursive:
            for child in self.children:
                child.set_guides_matrix(matrix_dict, recursive=recursive)


    def add_limb_geometries(self, geometries):
        """
        Connect the given transform nodes to the LIMB_GEOMETRIES
        multi attribute of the models.
        """
        for geo in geometries:
            assert isinstance(geo, pm.nt.Transform), ('Expected transform node'
                                                      f', got: {geo} of type: '
                                                      f'{type(geo)}.')

        for geo in geometries:
            self.connect_multi_element(geo, AttributeRegistry.LIMB_GEOMETRIES)

    def remove_limb_geometries(self):
        geometries = self.limb.element.get_list(
                AttributeRegistry.LIMB_GEOMETRIES)
        self.delete_attr(AttributeRegistry.LIMB_GEOMETRIES)
