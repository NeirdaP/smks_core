from typing import List, Dict, Any, Optional, Tuple

import pymel.core as pm
from pymel.core import PyNode, Attribute

from smks_core.logging import LOGGER
from smks_core.maya.naming_conventions.enums import RiggingNodeType
from smks_core.maya.naming_conventions.naming_convention import (
    NamingConvention)
from smks_core.maya.naming_conventions.tools import get_convention
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.set.cmds import set_attribute_value
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MissingLimbModelAttributeError,
                                         NotDeletedError,
                                         MultipleChildrenLimbsError)
from smks_core.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.pymonk.maya.builders.limb_initializers.limb_initializer import (
    LimbInitializer)
from smks_core.pymonk.maya.maya_limb_attribute_value_manager import (
    MayaLimbAttributeValueManager)
from smks_core.pymonk.maya.maya_limb_connection_manager import (
    MayaLimbConnectionManager)
from smks_core.pymonk.maya.maya_limb_graph_representation_manager import (
    MayaLimbGraphRepresentationManager)
from smks_core.pymonk.maya.maya_limb_guides_builder_manager import (
    MayaLimbGuidesBuilderManager)
from smks_core.pymonk.maya.maya_limb_hierarchy_manager import (
    MayaLimbHierarchyManager)
from smks_core.pymonk.maya.maya_limb_mod_builder_manager import (
    MayaLimbModBuilderManager)
from smks_core.pymonk.maya.maya_limb_naming_manager import (
    MayaLimbNamingManager)
from smks_core.pymonk.maya.maya_limb_post_rig_builder_manager import (
    MayaLimbPostRigBuilderManager)
from smks_core.pymonk.limbs.limb_progress_manager import LimbProgressManager
from smks_core.pymonk.maya.maya_limb_elements_manager import (
    MayaLimbElementsManager)
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.maya_limb_rig_builder_manager import (
    MayaLimbRigBuilderManager)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model
from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.maya_limb_model_tools import get_limb_model_children
from smks_core.pymonk.settings.graph_settings import get_units_from_pixels
from smks_core.python.object_types import check_type


class MayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """
    def __init__(self, maya_limb_model: MayaLimbModel):
        check_type(maya_limb_model, MayaLimbModel, 'maya_limb_model')
        super().__init__(maya_limb_model)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    @property
    def model(self):
        return self._model

    @model.setter
    def model(self, model: MayaLimbModel):
        self._model = model
        self._init_from_model()

    @property
    def namespace(self):
        return self.model.namespace()

    @property
    def unique_label(self) -> Optional[str]:
        """
        Returns: <limb_label><increment>
        """
        if self.model is None:
            return None
        core_name = self.attribute.limb_label
        check_type(core_name, str, 'core_name')
        increment = self.attribute.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def attribute(self):
        if self._attribute is None:
            self._attribute = MayaLimbAttributeValueManager(self)
        return self._attribute

    @property
    def hierarchy(self):
        if self._hierarchy is None:
            self._hierarchy = MayaLimbHierarchyManager(self)
        return self._hierarchy

    @property
    def parent(self) -> Optional['MayaLimb']:
        parent_model = self.hierarchy.get_parent_model()
        if parent_model is None:
            return
        parent_limb = MayaLimb(parent_model)
        return parent_limb

    @parent.setter
    def parent(self, parent: 'MayaLimb'):
        self.hierarchy.set_parent(parent.model)

    @property
    def root(self) -> 'MayaLimb':
        """
        Returns:
            root maya limbs
        """
        return self._recursively_get_root_limb(self)

    @property
    def children(self) -> Optional[List['MayaLimb']]:
        children = []
        for child_limb_model_name in self.get_models_children():
            child_limb_model = MayaLimbModel(child_limb_model_name)
            child_limb = self.__class__(child_limb_model)
            children.append(child_limb)
        return children

    @property
    def connections(self):
        if self._connections is None:
            self._connections = MayaLimbConnectionManager(self)
        return self._connections

    @property
    def elements(self):
        if self._elements is None:
            self._elements = MayaLimbElementsManager(self)
        return self._elements

    @property
    def graph_representation(self):
        if self._graph_representation is None:
            self._graph_representation = MayaLimbGraphRepresentationManager(
                    self)
        return self._graph_representation

    @property
    def naming(self) -> Optional[MayaLimbNamingManager]:
        if self._naming is None:
            self._naming = MayaLimbNamingManager(self)
        return self._naming

    @property
    def guide(self):
        if self._guide is None:
            self._guide = MayaLimbGuidesBuilderManager(self)
        return self._guide

    @property
    def mod(self):
        if self._mod is None:
            self._mod = MayaLimbModBuilderManager(self)
        return self._mod

    @property
    def rig(self):
        if self._rig is None:
            self._rig = MayaLimbRigBuilderManager(self)
        return self._rig

    @property
    def post_rig(self):
        if self._post_rig is None:
            self._post_rig = MayaLimbPostRigBuilderManager(self)
        return self._post_rig

    @property
    def progress(self):
        if self._progress is None:
            self._progress = LimbProgressManager(self)
        return self._progress

    @property
    def is_foot(self):
        if self.attribute.build_type == PymonkEnum.FOOT:
            return True
        return False

    @property
    def followers(self) -> List['MayaLimb']:
        return list(map(MayaLimb, self.elements.follower_models))

    @property
    def leader(self) -> Optional['MayaLimb']:
        leader_model = self.elements.leader_model
        if leader_model:
            return MayaLimb(leader_model)
        return None

    @property
    def naming_convention(self) -> NamingConvention:
        return get_convention(self.attribute.naming_convention_name)

    @unlock_model
    def update_model_name(self) -> Optional[Tuple[str, MayaLimbModel]]:
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        Returns:
            New name if renamed, else None
        """
        new_name = self.naming_convention.get_name(
                core_name=self.unique_label,
                item_type=RiggingNodeType.LIMB,
                side=self.attribute.side,
                extra_part='')
        old_name = self.model.nodeName()
        if old_name != new_name:
            result = self.model.rename(new_name)
            return old_name, result
        return None

    def initialize(self, limb_settings: LimbSettings):
        return LimbInitializer(self, limb_settings)


    def set_level_of_detail(self, level, recursive):
        """
        Set the level of detail for the display attributes of the current limb.

        Args:
            level: The level of detail.
            recursive (bool): recursion state

        Returns:
            None.

        Raises:
            ValueError: If the level is not between 1 and 3.
        """
        assert -1 < level < 3, f'Expected a level of 0, 1 or 2, got: {level}.'
        level_0_attributes = (None,)
        level_1_attributes = (AttributeRegistry.BEND_ANIMS_DISPLAY,)
        level_2_attributes = (AttributeRegistry.BEND_ANIMS_DISPLAY,
                              AttributeRegistry.MICRO_ANIMS_DISPLAY)
        visible_attributes = (level_0_attributes, level_1_attributes,
                              level_2_attributes)[level]
        for attribute_name in level_2_attributes:
            try:
                attribute = self.attribute.get(attribute_name)
                state = attribute_name in visible_attributes
                attribute.set(state)
            except MissingLimbModelAttributeError as e:
                pass

        if recursive:
            for child in self.hierarchy.children:
                child.set_level_of_detail(level, recursive=recursive)

    @unlock_model
    def set_model_attribute_value(self, attribute_name: str, value):
        set_attribute_value(f'{self.model}.{attribute_name}', value)

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.model))

    def update_from_current_settings(self, limb_settings: LimbSettings):
        """
        Update given limb_settings from self's settings.
        Args:
            limb_settings:
        """
        for attr in AttributeRegistry.USER_SETTINGS:
            setattr(limb_settings, attr, self.attribute.get_value(attr))

    def apply_settings_dict(self, settings_dict: Dict[CustomAttribute, Any]):
        for attribute_name, value in settings_dict.items():
            try:
                self.attribute.set(attribute_name, value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))

        # color is not stored and has to be updated from side value (if any).
        side = settings_dict.pop(AttributeRegistry.SIDE, None)
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.attribute.set(AttributeRegistry.COLOR, color)

    def delete_model(self):
        """
        Unlock, then delete given pymel limbs.
        """
        model = self.model
        LOGGER.info(f'Deleting limb models: {model}')
        pm.select(clear=True)
        pm.lockNode(model, lock=False)
        pm.delete(model)
        if pm.objExists(model):
            pm.lockNode(model, lock=True)
            for relative in pm.listRelatives(model, c=True):
                LOGGER.warning(f'{relative}')
            raise NotDeletedError(f' Cannot delete \'{model}\' as it has '
                                  'locked or read-only children.')

    def delete(self, protected_groups: bool=False, recursive: bool=False):
        """
        Delete current limb.
        Args:
            protected_groups: Set to True to delete protected groups.
            recursive: Set to True to recursively delete children limbs first.

        Returns:
            None
        """
        if recursive:
            for child in self.hierarchy.children:
                child.delete(recursive=recursive)
        LOGGER.info(f'Deleting: {self}')
        self.rig.delete_rig()
        self.mod.delete_mod()
        self.guide.delete_guides()
        if protected_groups and self.elements.protected_groups:
            self.rig.delete_protected_groups()
        if self.attribute.build_type == PymonkEnum.ROOT:
            return
        self.delete_model()
        self.progress.run_progress_handlers()

    @property
    def config(self) -> Dict[CustomAttribute, Any]:
        config_dict = {}
        for attr_name in AttributeRegistry.LIMB_SETTINGS:
            try:
                value = self.attribute.get_value(attr_name)
                if attr_name in (AttributeRegistry.GRAPH_POSITION,
                                 AttributeRegistry.GRAPH_OFFSET):
                    config_dict[attr_name] = get_units_from_pixels(value)
                else:
                    config_dict[attr_name] = value
            except pm.MayaAttributeError:
                continue
        config_dict[AttributeRegistry.RADIUS] = self.attribute.radius
        return config_dict

    def add_and_set(self, custom_attribute: CustomAttribute):
        """
        Set model attribute corresponding to custom_attribute, or add it
        first if necessary.
        Args:
            custom_attribute:
        """
        try:
            attr = self.attribute.get(custom_attribute)
        except MissingLimbModelAttributeError as e:
            LOGGER.warning(f'{e}')
            attr = self.attribute.add(custom_attribute)
        attr = self.attribute.set(custom_attribute)

    def get_dict(self, config: bool=True) -> dict:
        """
        This method generates a hierarchical structure dictionary that
        represents the limb and its children. The structure includes a
        dictionary for the limb and its child limbs, forming a tree-like
        representation.

        Args:
            config (optional): Indicates whether to include limb
            configuration data in the structure dictionary (default is True).

        Returns:
            dict: A hierarchical structure dictionary with limb and its
            children.
        """
        children = self.hierarchy.children
        children_key = PymonkEnum.CHILDREN_KEY  # 'children' str
        children_dicts_list = [_.get_dict(config=config) for _ in children]
        limb_dict = {children_key: children_dicts_list}
        if config:
            limb_dict.update(self.config)
        return {self.attribute.type: limb_dict}

    def get_default_local_position(self) -> List[float]:
        """
        Returns:
            default 3D vector models local position calculated from:
            limb settings offset + parent_length * parent_direction
        """
        parent = self.hierarchy.parent
        offset = self.settings.offset
        parent_len = parent.attribute.length if parent else 0
        parent_direction = parent.attribute.direction if parent else [0, 0, 0]
        # get new child_pymel_limb position
        return [o + parent_len * pd for o, pd in zip(offset, parent_direction)]

    def get_first_parent_limb_of_type(self, sought_type: str,
                                      recursive: bool=True) -> 'MayaLimb':
        """
        Return the first pymel_limbs instance of sought_type (assuming there
        is one.)
        Args:
            sought_type: build type name.
            recursive: defaults to True.

        Returns:
            MayaLimb instance
        """
        if self.attribute.build_type == sought_type:
            return self
        if recursive:
            return self.parent.get_first_parent_limb_of_type(
                    sought_type, recursive=recursive)

    def get_element_plug_attribute(self, element: PyNode,
                                    plug_name: CustomAttribute) -> Attribute:
        """
        Args:
            element:
            plug_name:

        Returns:

        """
        assert isinstance(plug_name, CustomAttribute), (
            f'Expected an AttributeModel, got: {plug_name} '
            f'of type: {type(plug_name)}.')
        if isinstance(element, MayaLimbModel):
            limb = MayaLimb(element)
            plug_attr = limb.attribute.add(plug_name)
        else:
            element_locked = pm.lockNode(element, q=True, lock=True)
            if True in element_locked:
                pm.lockNode(element, lock=False)
            # element_plug_attribute = add_attr(element,
            #                                   plug_name.attribute_type,
            #                                   plug_name,
            #                                   **plug_name.get_kwargs())
            plug_attr = add_model_attribute(f'{element}', plug_name)
            if True in element_locked:
                pm.lockNode(element, lock=True)
        return plug_attr

    def _recursively_get_root_limb(self, limb: 'MayaLimb') -> 'MayaLimb':
        """

        Args:
            limb:

        Returns:
            highest limbs of type root of the chain (Bottom-up method).
        """
        check_type(limb, Limb, 'limb')
        if limb.is_root:
            return limb
        return self._recursively_get_root_limb(limb.parent)

    def get_child_of_types(self, limb_types: List[str]) -> 'MayaLimb':
        children_of_type = []
        for limb_type in limb_types:
            child_of_type = self.get_child_of_type(limb_type)
            if child_of_type:
                children_of_type.append(child_of_type)
        amount = len(children_of_type)
        if amount == 1:
            return children_of_type[0]
        raise MultipleChildrenLimbsError(f'Expected a single child of types: '
                                         f'{limb_types}, got: '
                                         f'{children_of_type}.')

    def get_child_of_type(self, limb_type: str) -> Optional['MayaLimb']:
        children_of_type = self.get_children_of_type(limb_type, recursive=True)
        amount = len(children_of_type)
        if not amount:
            return None
        if amount == 1:
            return children_of_type[0]
        raise MultipleChildrenLimbsError(f'Expected a single child of type: '
                                         f'{limb_type}, got: '
                                         f'{children_of_type}.')

    def get_children_of_type(self, limb_type,
                             recursive: bool=False) -> List['MayaLimb']:
        children = self.children
        children_of_type = [_ for _ in children if _.type == limb_type]
        if children_of_type:
            return children_of_type
        if recursive:
            for child in children:
                children_of_type += child.get_children_of_type(
                        limb_type, recursive=recursive)
            return children_of_type


