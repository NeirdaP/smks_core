from collections import OrderedDict

import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.maya.nodes.xforms.change_shape import set_items_shape_data
from smks_core.maya.nodes.xforms.joints.joints import get_joint_radius
from smks_core.maya.rigging.script_curve import get_curve_scripts

from smks_core.maya.pymel.virtual_instances.get import (
    get_virtual_instance_from_name)

from smks_core.maya.naming_conventions.enums import RiggingNodeType

from smks_core.maya.nodes.xforms.pymel import (get_world_matrix,
                                               set_world_matrix)
from smks_core.pymonk.limbs.settings.limb_exceptions import AssetNameError
from smks_core.pymonk.limbs.settings.tools import get_limb_settings

from smks_core.pymonk.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.pymonk.maya.maya_limb_models.maya_limb_model_tools import (
    get_limb_models, get_limb_models_of_build_type, make_sure_root_is_unique,
    rename_existing_limb_models_of_same_type)
from smks_core.pymonk.maya.builders.builder_tools import (
    get_maya_limb_model_from_name)
from smks_core.python.object_types import check_type


from smks_core.pymonk.enums.pymonk_enum import PymonkEnum

from smks_core.pymonk.exceptions import (NoGuidesError, BaseGuideError,
                                         GlobalIndexError)

from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings


class MayaLimbModelManager(object):
    _RIG_NODE_TYPE = RiggingNodeType.LIMB
    _CHILDREN_KEY = PymonkEnum.CHILDREN_KEY


    def __init__(self):
        super().__init__()

    def _get_limb_model_from_limb_settings(
            self,
            limb_settings: LimbSettings=None,
            build_type: str=None,
            asset_name: str=None,
            naming_convention_name: str=None) -> MayaLimbModel:
        """
        Create new MayaLimbModel instance from LimbSettings or limb_type.
        Args:
            limb_settings: LimbSettings instance.
            build_type: limb type name
            asset_name: asset name for root limb only.
            naming_convention_name:

        Returns:

        """
        if limb_settings:
            check_type(limb_settings, LimbSettings, 'limb_settings')
        elif build_type:
            check_type(build_type, str, 'build_type')
            limb_settings = get_limb_settings(build_type)
            if build_type == PymonkEnum.ROOT:
                if not asset_name:
                    raise AssetNameError('Root MayaLimbModels must be given '
                                         f'an asset name, got: {asset_name}.')
                limb_settings.asset_name = asset_name
        else:
            raise ValueError('Expected either limb_settings or limb_type, '
                             f'got: {limb_settings, build_type}.')
        if naming_convention_name:
            limb_settings.naming_convention_name = naming_convention_name
        model = self.create_limb_model(limb_settings)

        return model

    def get_limb_model(self,
                       limb_model: MayaLimbModel=None,
                       build_type: str=None,
                       limb_settings: LimbSettings=None,
                       asset_name=None,
                       naming_convention_name: str=None) -> MayaLimbModel:
        if limb_model:
            if isinstance(limb_model, str):
                limb_model = get_maya_limb_model_from_name(name=limb_model)
        else:
            limb_model = self._get_limb_model_from_limb_settings(
                    limb_settings=limb_settings,
                    build_type=build_type,
                    asset_name=asset_name,
                    naming_convention_name=naming_convention_name)
        check_type(limb_model, MayaLimbModel, 'model')
        return limb_model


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
        limb_models_of_type = get_limb_models_of_build_type(limb_label,
                                                                side=side,
                                                                increment=None)
        if limb_models_of_type:
            return len(limb_models_of_type) + 1
        return 0

    @classmethod
    def get_new_or_existing_limb_model(cls, limb_model_name) -> MayaLimbModel:
        check_type(limb_model_name, str, 'limb_model_name')
        return get_virtual_instance_from_name(limb_model_name, MayaLimbModel)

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
        rename_existing_limb_models_of_same_type(limb_label, side, adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        ls.increment = self._get_limb_type_next_increment(
                limb_label=limb_label, side=side)

        is_root = limb_label == PymonkEnum.ROOT
        if get_limb_models(ignore_referenced=ignore_referenced):
            make_sure_root_is_unique(is_root,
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
            LOGGER.info(f'limb_model: {limb_model}')

            rename_existing_limb_models_of_same_type(limb_label, side)
        return limb_model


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
        limb_model = self._get_limb_model(limb_label, limb_settings=ls)
        check_type(limb_model, MayaLimbModel, 'model')
        return limb_model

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
        geometries = self.limb.element.get_multi(
                AttributeRegistry.LIMB_GEOMETRIES)
        self.delete_attr(AttributeRegistry.LIMB_GEOMETRIES)
