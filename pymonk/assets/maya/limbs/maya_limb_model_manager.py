from collections import OrderedDict
from typing import List

import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION_NAME)
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.rigging.curve_tools import build_curve
from smks_core.maya.rigging.script_curve import get_curve_scripts
from smks_core.maya.rigging.update_item_shape import add_nurbs_shape_to_item

from smks_core.maya.naming_conventions.sides import (get_mirror_side_name,
                                                     get_ordered_sides)
from smks_core.maya.pymel.virtual_instances.get import (
    get_virtual_instance_from_name)

from smks_core.maya.naming_conventions.enums import (
    RiggingNodeType)

from smks_core.maya.nodes.xforms.pymel import (get_world_matrix,
                                               set_world_matrix)
from smks_core.pymonk.assets.maya.limbs.model.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.assets.maya.limbs.model.tools import list_limb_models

from smks_core.python.time import measure_elapsed_time

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import (NotDeletedError,
                                         NoMirrorLimbError,
                                         ExistingRootError,
                                         FollowerError,
                                         FollowerCycleError,
                                         NoGuidesError,
                                         BaseGuideError)

from smks_core.pymonk.assets.maya.limbs._maya_limb_progress_manager import (
    _MayaLimbProgressManager)
from smks_core.pymonk.assets.maya.limbs.model.attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.assets.maya.limbs.model.pymel_limb_decorators import (
    unlock_model)
from smks_core.pymonk.assets.maya.limbs.settings import LimbSettingsManager
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)

from smks_core.pymonk.settings.graph_settings import get_units_from_pixels


class MayaLimbModelManager(_MayaLimbProgressManager):
    _RIG_NODE_TYPE = RiggingNodeType.LIMB
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY

    @staticmethod
    def is_referenced_old(maya_node):
        try:
            pm.referenceQuery(maya_node, referenceNode=True)
            return True
        except RuntimeError as e:
            return False

    @staticmethod
    def is_referenced(maya_node):
        try:
            pm.referenceQuery(maya_node, referenceNode=True)
            return True
        except RuntimeError as e:
            return False

    @staticmethod
    def get_hierarchy_depth(transform):
        """
        Get the depth of a transform in the hierarchy by counting how many
        ancestors it has.
        The root node will have a depth of 0.
        """
        depth = 0
        while cmds.listRelatives(transform, fullPath=True, parent=True):

            transform = cmds.listRelatives(transform, fullPath=True,
                                           parent=True)[0]
            depth += 1
        LOGGER.info(f'Transform: {transform}\'s depth is: {depth}')
        return depth

    @classmethod
    def sort_limbs(cls, limbs: List) -> list:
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
            depth = cls.get_hierarchy_depth(limb.model.longName())
            global_index = limb.global_index
            transform_depth_pairs.append((limb, depth, global_index))

        # Sort based on the depth (the second element of the tuple)
        sorted_transforms = sorted(transform_depth_pairs,
                                   key=lambda pair: (pair[1], pair[2]))

        # Return only the transforms (first element of each tuple) in sorted order
        return [transform for transform, depth, index in sorted_transforms]

    @classmethod
    def get_limb_models(cls, ignore_referenced: bool=False) -> list:
        """

        Args:
            ignore_referenced: Set to True to ignore referenced limb models.

        Returns:
            List of limb models
        """
        limb_models = list_limb_models()
        if ignore_referenced:
            return [_ for _ in limb_models if not cls.is_referenced(_)]
        return limb_models

    def __init__(self, model=None, limb_settings=None, limb_type=None,
                 parent=None, position=None,
                 naming_convention_name=DEFAULT_NAMING_CONVENTION_NAME):
        super().__init__()
        self._limb_settings = None
        if model:
            if isinstance(model, str):
                model = get_virtual_instance_from_name(model,
                                                       self._LIMB_MODEL_TYPE)
            self.model = model
        else:
            if not limb_settings:
                report = f'got: {limb_type} (type: {type(limb_type)}).'
                assert isinstance(limb_type, str), (f'Expected a limb_type,'
                                                    f' {report}')
                assert isinstance(limb_type, str), (f'Expected a limb_Type of '
                                                    f'type str, {report}')
                self.limb_settings = self.get_limb_settings(limb_type)
            else:
                self.limb_settings = limb_settings
            self.limb_settings.naming_convention_name = naming_convention_name
            self.model = self.create_limb_model(self.limb_settings)

        if not isinstance(self.model, self._LIMB_MODEL_TYPE):
            raise TypeError(f'Expected model of type '
                            f'{self._LIMB_MODEL_TYPE}, got: {self.model} of '
                            f'type: {type(self.model)}')
        if parent:
            self.set_parent(parent)
            self.set_model_position(position=position)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def namespace(self):
        return self.model.namespace()

    @property
    def protected_groups(self):
        return self.get_elements(Ae.PROTECTED_ELEMENTS)

    @property
    def eye_radius_attr(self):
        return self.get_attribute(Ae.EYE_RADIUS)

    @classmethod
    def get_limb_models_of_type(
            cls, limb_type, side=None, increment=None, cached_limb_models=(),
            ignore_referenced=False) -> List[MayaLimbModel]:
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
            limb_models = cls.get_limb_models(ignore_referenced)
        else:
            limb_models = cached_limb_models

        limb_models_of_type = set()
        for limb_model in limb_models:
            limb_model_type = limb_model.otherType.get()
            if limb_model_type == limb_type:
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
    def _get_limb_type_next_increment(cls, limb_type, side=None):
        """
        Return the increment to create a new LimbModel of given limb_type to
        avoid name clashes.
        :param limb_type: Pymonk limbs type
        :type limb_type: str
        :param side: Pymonk side name
        :type side: str
        :return: increment value
        :rtype: int
        """
        limb_models_of_type = cls.get_limb_models_of_type(limb_type, side=side,
                                                          increment=None)
        if limb_models_of_type:
            return len(limb_models_of_type) + 1
        return 0

    @classmethod
    def get_new_or_existing_limb_model(cls, limb_model_name) -> MayaLimbModel:
        LOGGER.debug(f'Getting new or existing limb_models from name'
                     f' {limb_model_name}...')
        return get_virtual_instance_from_name(limb_model_name,
                                              cls._LIMB_MODEL_TYPE)

    def _make_sure_root_is_unique(self, is_root, ignore_referenced=False):
        """
        Check of required limb_models is of type root and if no other root
        exists.
        :param is_root: True if trying to create a new root, or False otherwise
        :type is_root: bool
        :raises:
            ExistingRootError: if a root PymelLimb already exist in the scene.
        """
        existing_root_models = self.get_limb_models_of_type(
            PymonkEnum.ROOT, ignore_referenced=ignore_referenced)
        if is_root and existing_root_models:
            raise ExistingRootError('Only one single Asset Root can exist '
                                    'in a scene.')

    def _get_limb_model(self, core_name, limb_settings=None,
                        force_create=False, ignore_referenced=False):
        """
        Return a PymelLimb from a given name, whether it exists or not. If it
        exists, return an instance of the LimbLoc PymelNode, and if not, create
        one and return it.
        :param core_name: Core Name of the desired LimbLoc
        :type core_name: str
        :param limb_settings: Limb settings instance
        :type limb_settings: AbstractLimb
        :param force_create: Set to True if you want to force the creation of a
        new PymelLimb
        :type force_create: bool
        :return: new or already existing LimbLoc Pymel instance
        :rtype: PymelLimb
        """
        ls = limb_settings
        if not isinstance(ls, LimbSettings):
            raise TypeError(f'Expected settings inheriting from {LimbSettings}'
                            f', got: {type(ls)} inheriting from {super(ls)}.')
        naming_convention = get_convention(ls.naming_convention_name)
        limb_type = core_name
        side = ls.side
        self.rename_existing_limb_models_of_same_type(limb_type, side,
                                                      adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        ls.increment = self._get_limb_type_next_increment(
            limb_type=limb_type, side=side)

        is_root = limb_type == PymonkEnum.ROOT
        if self.get_limb_models(ignore_referenced=ignore_referenced):
            self._make_sure_root_is_unique(is_root,
                                           ignore_referenced=ignore_referenced)

        if force_create:
            limb_model = None
        else:
            # Build limb_models name
            limb_model_name = naming_convention.get_name(
                core_name, RiggingNodeType.LIMB, side=side, extra_part='')
            limb_model = self.get_new_or_existing_limb_model(limb_model_name)
            # limb_settings.initialize(limb_model)
            initializer = ls.get_initializer()
            initializer(limb_model, ls)
            self.rename_existing_limb_models_of_same_type(limb_type, side)
        return limb_model

    def rename_existing_limb_models_of_same_type(self, limb_type, side,
                                                 adding=False) -> list:
        """
        Rename previously existing limb_models of the same type and side to
        avoid, based on their global_index to avoid situations like:
        left_arm_limbs =
            - [l_arm_limb, l_arm2_limb, l_arm3_limb, etc...]
            or
            - left_arm_limbs = [l_arm1_limb, l_arm4_limb, l_arm_5_limb, etc...]
        :param limb_type: limbs type name
        :type limb_type: str
        :param side: side name
        :type side: str
        :param adding: True to force increment even when only one of his type
        exists. Necessary when adding a second limb_models of particular type
        for the first time.
        :type adding: bool
        :return: a list of tuples (before and after renamed limb models)
        :rtype: list
        """
        renamed_limb_models = []
        for ordered_side in get_ordered_sides(side):
            limbs_of_type = self.filter_limbs(limb_type, side=ordered_side)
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

    def get_default_local_position(self):
        """
        Get default model local position calculated from limb settings offset +
        parent_length * parent_direction
        :return: 3D vector for default limbs position
        :rtype: list
        """
        parent = self.parent
        offset = self.limb_settings.offset
        parent_len = parent.length if parent else 0
        parent_direction = parent.direction if parent else [0, 0, 0]
        # get new child_pymel_limb position
        return [o + parent_len * pd for o, pd in zip(offset, parent_direction)]

    def create_limb_model(self, limb_settings):
        """
        Get a limbs instance of the required limb_type
        :param limb_settings: required limbs settings
        :type limb_settings: LimbSettings
        :raise TypeError: if limb_type argument is not a string
        :return: Limb instance
        :rtype: Limb
        """
        ls = limb_settings
        assert isinstance(ls, LimbSettings), (f'Expected limb_settings of '
                                              f'type LimbSettings, got: {ls}'
                                              f' of type {type(ls)}.')
        assert ls.global_index is not None, (
            'Expected limb_settings with a specified global_index. Please set '
            'the limb_settings.global_index property first.')
        # Get a new limb_models
        return self._get_limb_model(core_name=ls.limb_type, limb_settings=ls)

    def set_model_position(self, position=None):
        default_position = self.get_default_local_position()
        local_position = position if position else default_position
        self.model.t.set(*local_position)

    @unlock_model
    def update_model_name(self):
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        :return: New name if renamed, else None
        :rtype: str, None
        """
        new_name = self.naming_convention.get_name(
            core_name=self.label, item_type=self._RIG_NODE_TYPE,
            side=self.side, extra_part='')
        old_name = self.model.nodeName()
        if old_name != new_name:
            result = self.model.rename(new_name)
            return old_name, result
        return None

    @unlock_model
    def set_parent(self, parent):
        assert self.model, (f'Expected a model, got: {self.model}. '
                            f'Cannot set a parent without a model. Please set '
                            'the model property before using this the '
                            'set_parent method.')
        return self.model.setParent(parent.model)

    @staticmethod
    def get_limb_settings(limb_type, global_index=None) -> LimbSettings:
        """
        :param limb_type: limb_type name string
        :type limb_type: str
        :param global_index: optional global index integer
        (for creation mostly)
        :type global_index: None, int
        :return: BaseLimb instance, based on given limb_type name
        :rtype: AbstractLimb
        """
        limb_settings = LimbSettingsManager.get_from_name(limb_type)
        if global_index is not None:
            limb_settings.global_index = global_index
        return limb_settings

    def delete_model(self):
        """
        Unlock, then delete given pymel limbs.
        """
        model = self.model
        LOGGER.info(f'Deleting limb model: {model}')
        pm.select(clear=True)
        pm.lockNode(model, lock=False)
        pm.delete(model)
        if pm.objExists(model):
            pm.lockNode(model, lock=True)
            for relative in pm.listRelatives(model, c=True):
                LOGGER.warning(f'{relative}')
            raise NotDeletedError(f' Cannot delete \'{model}\' as it has '
                                  'locked or read-only children.')

    @property
    def is_sided(self):
        return self.model.side.get() in (1, 2)

    @property
    def config(self):
        config_dict = {}
        for attr_name in Ae.LIMB_SETTINGS:
            try:
                value = self.get_attribute_value(attr_name)
                if attr_name in (Ae.GRAPH_POSITION, Ae.GRAPH_OFFSET):
                    config_dict[attr_name] = get_units_from_pixels(value)
                else:
                    config_dict[attr_name] = value
            except pm.MayaAttributeError:
                continue
        # override side index (int) by side_name (str)
        # config_dict['side'] = self.side
        config_dict[Ae.RADIUS] = self.radius
        return config_dict

    # def get_limbs_of_type(self, limb_type, side=None, increment=None):
    #     """
    #     Return a list of MayaLimb instances with the given limb_type
    #     :param limb_type: limb_type
    #     :type limb_type: str, unicode
    #     :param side: limbs side name
    #     :type side: str, unicode
    #     :param increment: limbs increment (when more than one of the same
    #     type)
    #     :type increment: int, None
    #     :return: list of PymelLimb instances
    #     :rtype: list
    #     """
    #     limbs_of_type = set()
    #     all_limbs = map(self.__class__, self.limb_models)
    #     for limb in all_limbs:
    #         if limb.type == limb_type:
    #             if all([not side, not increment]):
    #                 # limb matches specified type
    #                 limbs_of_type.add(limb)
    #             else:
    #                 _side = limb.side
    #                 _increment = limb.increment
    #                 if all([side, increment, _side == side,
    #                         _increment == increment]):
    #                     limbs_of_type.add(limb)
    #                 elif all([side, not increment, _side == side]):
    #                     # limb matches specified type and side
    #                     limbs_of_type.add(limb)
    #                 elif all([not side, increment, _increment == increment]):
    #                     # limb matches specified type and increment
    #                     limbs_of_type.add(limb)
    #
    #     return list(limbs_of_type)

    def matches_type(self, limb_type):
        result = self.type == limb_type.lower()
        return result

    def matches_side(self, side):
        result = side is None or self.side == side
        return result

    def matches_increment(self, increment):
        result = increment is None or self.increment == increment
        return result

    def matches_namespace(self, namespace):
        result = namespace is None or self.namespace == namespace
        return result

    @measure_elapsed_time
    def filter_limbs(self, limb_type, side=None, increment=None,
                     namespace=None):
        """
        Return a list of MayaLimb instances with the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :param side: limbs side name
        :type side: str, unicode
        :param increment: limbs increment (when more than one of the same type)
        :type increment: int, None
        :param namespace: limbs namespace
        :type namespace: str, None
        :return: list of PymelLimb instances
        :rtype: list
        """
        limbs_of_type = []
        all_limbs = map(self._LIMB_TYPE, self.get_limb_models())
        for limb in all_limbs:
            if all([limb.matches_type(limb_type),
                    limb.matches_side(side),
                    limb.matches_increment(increment),
                    limb.matches_namespace(namespace)]):
                limbs_of_type.append(limb)
        return limbs_of_type

    def get_mirror_limb(self, ignore_increment=False):
        """
        Return a limb with the same type and increment as self, but the
        opposite side. If given pymel limbs is center sided, returns None.
        :param ignore_increment: True if increment should match of False.
        :type ignore_increment: bool
        :return: mirror pymel limbs
        :rtype: PymelLimb
        :raises
            NoMirrorLimbError: if no mirror LimbModel could be found.
            IndexError: if more than 1 mirror LimbModel has been found.
        """
        kwargs = {'limb_type': self.type,
                  'side': get_mirror_side_name(self.side),
                  'increment': None if ignore_increment else self.increment,
                  'namespace': self.namespace}
        mirror_limbs = self.filter_limbs(**kwargs)
        if not mirror_limbs:
            raise NoMirrorLimbError(f'Could not find any mirror limb from '
                                    f'{self}.')
        if len(mirror_limbs) > 1:
            raise IndexError(f'Expected only 1 mirror limb, got '
                             f'{len(mirror_limbs)}')
        return mirror_limbs[0]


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

    @staticmethod
    def get_symmetric_value(source_value, mirror_vector=(-1, 1, 1)):
        """
        Return the given source value multiplied by mirror vector
        :param source_value:
        :param mirror_vector:
        :return: list
        """
        return [a * b for a, b in zip(source_value, mirror_vector)]

    @staticmethod
    def get_signed_value(source_value):
        """
        Return the given value multiplied by -1
        :param source_value:
        :return: list
        """
        return [-1 * a for a in source_value]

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
            (Ae.SYMMETRIC_ATTRIBUTES, self.get_symmetric_value,
             {'mirror_vector': mirror_vector}),
            (Ae.SIGNED_ATTRIBUTES, self.get_signed_value, {})]:
            for attr in attr_list:
                source_value = mirror_limb.get_attribute_value(attr)
                kwargs['source_value'] = source_value
                destination_value = method(**kwargs)
                try:
                    # self.model.set_locked_attribute(attr, destination_value)
                    self.set_attribute(attr, destination_value)
                except RuntimeError as e:
                    LOGGER.warning(str(e))

    def get_structure_dict(self, config=True):
        """
        This method generates a hierarchical structure dictionary that
        represents the limb and its children. The structure includes a
        dictionary for the limb and its child limbs, forming a tree-like
        representation.

        Args:
            config (bool, optional): Indicates whether to include limb
            configuration data in the structure dictionary (default is True).

        Returns:
            dict: A hierarchical structure dictionary with limb and its
            children.
        """
        limb_dict = {
            self._CHILDREN_KEY:[child.get_structure_dict(config=config)
                                for child in self.children]}
        if config:
            limb_dict.update(self.config)
        return {self.type: limb_dict}

    @unlock_model
    def add_follower(self, follower):
        """

        :param follower:
        :type follower:
        :return:
        :rtype:
        :raises
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        if follower.model in self.follower_models:
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        elif self.model in follower.follower_models:
            raise FollowerCycleError(f'Limb {self} is already a follower of '
                                     f'{follower}.')
        self.connect_multi_element(
                follower.model, Ae.FOLLOWERS,
                element_plug_attribute_name=Ae.FOLLOWER_PLUG)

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

    def set_guide_joints_shape_data(self, shape_data_dict, recursive=False):
        found_shape_data = 0
        guide_joints = self.guide_joints
        for guide_joint in guide_joints:
            name = guide_joint.nodeName()
            if name in shape_data_dict:
                shape_dicts = shape_data_dict.pop(name)
                if shape_dicts:
                    found_shape_data += 1
                    ref_shape_item = build_curve(
                        curve_script={name: shape_dicts}, direction=(0, 0, 0),
                        name=name, suffix='import#')
                    for shape in ref_shape_item.getShapes():
                        LOGGER.info(f'- shape (before add_shape_to_item): '
                                    f'{shape}')
                        LOGGER.info(f'shape.lineWidth.get(): '
                                    f'{shape.lineWidth.get()}')
                    add_nurbs_shape_to_item(guide_joint, ref_shape_item,
                                            replace_shape=True,
                                            scale=(1, 1, 1),
                                            smart_resize=False)

                    LOGGER.debug(f"Deleting ref_shape_item '{ref_shape_item}'"
                                 f"...")
                    pm.delete(ref_shape_item)
            else:
                LOGGER.debug(f'Unable to find item: {guide_joint}')
        LOGGER.debug(f'Found {found_shape_data}/{len(guide_joints)} shape '
                     f'data.')
        if recursive:
            for child in self.children:
                child.set_guide_joints_shape_data(shape_data_dict,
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

    def _get_builder_instances(self,  builder_names: (tuple, list)) -> list:
        from smks_core.pymonk.assets.maya.builders.config import (
            BUILDERS_MANAGER)
        builder_types = BUILDERS_MANAGER.get_builders(builder_names)
        return [builder(self.model, self.limb_settings)
                for builder in builder_types]

    def add_limb_geometries(self, geometries):
        """
        Connect the given transform nodes to the LIMB_GEOMETRIES
        multi attribute of the model.
        """
        for geo in geometries:
            assert isinstance(geo, pm.nt.Transform), ('Expected transform node'
                                                      f', got: {geo} of type: '
                                                      f'{type(geo)}.')

        for geo in geometries:
            self.connect_multi_element(geo, Ae.LIMB_GEOMETRIES)

    def remove_limb_geometries(self):
        geometries = self.get_elements(Ae.LIMB_GEOMETRIES)
        self.delete_attr(Ae.LIMB_GEOMETRIES)
