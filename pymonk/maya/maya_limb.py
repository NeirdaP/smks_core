from typing import Optional, List, Dict, Any

from maya import cmds
import pymel.core as pm
from pymel.core import PyNode, Attribute
from pymel.core.datatypes import Vector

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.maya.nodes.attributes.set.cmds import set_attribute_value
from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (LimbModelMultiAttributeError,
                                         MissingLimbModelAttributeError)
from smks_core.pymonk.maya.maya_limb_guides_builder_manager import (
    MayaLimbGuidesBuilderManager)
from smks_core.pymonk.maya.maya_limb_hierarchy_manager import (
    MayaLimbHierarchyManager)
from smks_core.pymonk.maya.maya_limb_mod_builder_manager import (
    MayaLimbModBuilderManager)
from smks_core.pymonk.maya.maya_limb_progress_manager import (
    MayaLimbProgressManager)
from smks_core.pymonk.maya.maya_limb_properties import MayaLimbProperties
from smks_core.pymonk.limbs.limb import Limb
from smks_core.pymonk.maya.maya_limb_rig_builder_manager import (
    MayaLimbRigBuilderManager)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.limb_model_decorators import unlock_model
from smks_core.pymonk.maya.maya_limb_model import MayaLimbModel
from smks_core.pymonk.maya.maya_limb_model_tools import (add_model_attribute,
                                                         get_limb_model_children)
from smks_core.python.object_types import check_type


class MayaLimb(Limb):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    def __init__(self, maya_limb_model: MayaLimbModel):
        super().__init__(maya_limb_model)
        self._model = None
        self._hierarchy = MayaLimbHierarchyManager(self)
        self._elements = MayaLimbProperties(self)
        self._progress = MayaLimbProgressManager(self)
        self._guide = MayaLimbGuidesBuilderManager()
        self._mod = MayaLimbModBuilderManager()
        self._rig = MayaLimbRigBuilderManager()
        self._post_rig = MayaLimbPostRigBuilderManager()

    @property
    def hierarchy(self):
        return self._hierarchy

    @property
    def elements(self):
        return self._elements

    @property
    def parent(self) -> Optional[Limb]:
        parent_model = self.hierarchy.get_parent_model()
        if parent_model is None:
            return
        parent_limb = self.__class__(parent_model)
        return parent_limb

    @property
    def children(self) -> Optional[List[Limb]]:
        children = []
        for child_limb_model_name in self.get_models_children():
            child_limb_model = MayaLimbModel(child_limb_model_name)
            child_limb = self.__class__(child_limb_model)
            children.append(child_limb)
        return children

    @property
    def side(self) -> Optional[str]:
        """
        Returns:
            Enum label associated with current side enum index (Left, Right,
            Center, None).
        """
        side_attr = self.model.side
        enum_dict = side_attr.getEnums()
        current_index = side_attr.get()
        side_name = enum_dict.get(current_index)
        return side_name.lower() if side_name != 'None' else None

    @property
    def limb_label(self):
        return self.model.otherType.get()

    @property
    def build_type(self):
        return self.get_attribute_value(AttributeRegistry.BUILD_TYPE)

    @build_type.setter
    def build_type(self, new_build_type: str):
        LOGGER.info(f'Setting {self}\'s new_build_type: {new_build_type} ...')
        if not isinstance(new_build_type, str):
            raise ValueError('Expected a new_build_type of type str, got: '
                             f'{new_build_type} of type: '
                             f'{type(new_build_type)}.')
        self.set_attribute(AttributeRegistry.BUILD_TYPE, new_build_type)

    @property
    def increment(self) -> int:
        return self.get_attribute_value(AttributeRegistry.INCREMENT)

    @increment.setter
    def increment(self, value):
        # self.model.set_locked_attribute(Ae.INCREMENT, value)
        self.set_attribute(AttributeRegistry.INCREMENT, value)

    @property
    def unique_label(self) -> Optional[str]:
        """
        Returns: <limb_label><increment>
        """
        if self.model is None:
            return None
        core_name = self.limb_label
        check_type(core_name, str, 'core_name')
        increment = self.increment
        increment = str(increment) if increment else ''
        return f'{core_name}{increment}'

    @property
    def progress(self):
        return self._progress

    @property
    def guide(self):
        return self._guide

    @property
    def mod(self):
        return self._mod

    @property
    def rig(self):
        return self._rig

    @property
    def post_rig(self):
        return self._post_rig

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.model.side.set(lock=False)
        self.model.side.set(str(side).capitalize(), lock=lock)

    def set_type(self, limb_type: str, lock=False):
        self.model.otherType.set(lock=False)
        self.model.otherType.set(limb_type, lock=lock)

    @unlock_model
    def set_attribute(self, attr_name: str, value: Any):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        Args:
            attr_name: name of a PymelLimb attribute
            value: new value of the attribute
        """
        # Setting side differently than the rest
        if attr_name == AttributeRegistry.SIDE:
            check_type(value, str, 'value')
            value = value.capitalize()
            self.set_side(value, lock=True)
        elif attr_name == AttributeRegistry.TYPE:
            check_type(value, str, 'value')
            self.set_type(value, lock=True)
        else:
            attr = self.get_attribute(attr_name)
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)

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
                attribute = self.get_attribute(attribute_name)
                state = attribute_name in visible_attributes
                attribute.set(state)
            except MissingLimbModelAttributeError as e:
                pass

        if recursive:
            for child in self.children:
                child.set_level_of_detail(level, recursive=recursive)

    def delete(self, recursive: bool, protected_groups=None):
        pass

    @property
    def type(self) -> str:
        # if self.model is None:
        #     return None
        # build_type = f'{self.model}.{AttributeRegistry.BUILD_TYPE}'
        # value = cmds.getAttr(build_type)
        # check_type(value, str, 'core_name')
        # return value
        return self.get_model_attribute_value(AttributeRegistry.BUILD_TYPE)

    @property
    def global_index(self) -> int:
        return self.get_model_attribute_value(AttributeRegistry.GLOBAL_INDEX)

    def get_model_attribute_value(self, attribute_name):
        return cmds.getAttr(f'{self.model}.{attribute_name}')

    @unlock_model
    def set_model_attribute_value(self, attribute_name, value):
        set_attribute_value(f'{self.model}.{attribute_name}', value)

    @unlock_model
    def add_limb_attribute(self,
                           model_attribute: CustomAttribute) -> Attribute:
        """
        Add a new attribute to the MayaLimbModel model and set its default
        value.
        Args:
            model_attribute: ModelAttribute

        Returns:
            Newly created Maya Pymel Attribute instance.
        """
        # self._init_limb_settings()
        limb_settings = self.limb_settings
        try:
            dv = getattr(limb_settings, model_attribute)
            if dv is not None:
                model_attribute.dv = dv
        except AttributeError as e:
            LOGGER.debug(str(e))
        new_attr = add_model_attribute(self.model, model_attribute)
        new_attr_dv = pm.addAttr(new_attr, q=True, dv=True)
        return new_attr

    def get_models_children(self) -> List[str]:
        return get_limb_model_children(str(self.model))

    def get_attribute(self, attribute_name: str) -> Attribute:
        """

        Args:
            attribute_name:

        Returns:
            a Maya Attribute of the MayaLimbModel model.
        """
        try:
            return get_pymel_attribute_instance(self.model, attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingLimbModelAttributeError(str(e))

    def get_attribute_value(self, attribute_model):
        if attribute_model == AttributeRegistry.SIDE:
            LOGGER.info(f'returning self.side: {self.side}')
            return self.side
        elif attribute_model == AttributeRegistry.TYPE:
            LOGGER.info(f'returning self.type: {self.type}')
            return self.type
        else:
            attribute = self.get_attribute(attribute_model)
            output = attribute.get()
            # Filter Vector class returned by Pymel on get float3 attributes
            return output.get() if isinstance(output, Vector) else output

    def get_elements(self, attribute_name) -> list:
        """
        Args:
            attribute_name: attribute name to search connections from

        Returns:
            all connections from given attribute or None

        Raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        try:
            attribute = self.get_attribute(attribute_name)
        except MissingLimbModelAttributeError:
            return []
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            return connections
        except pm.MayaAttributeError:
            return []

    def get_element(self, attribute_name: str) -> Optional[PyNode]:
        """

        Args:
            attribute_name: attribute name to search a connection from.

        Returns:
            first and unique connection found from given attribute.

        Raises:
            LimbModelMultiAttributeError: if given attribute has more than
            one node connected.
        """
        connections = self.get_elements(attribute_name)
        if not connections:
            return None
        if len(connections) > 1:
            raise LimbModelMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        return connections[0]

    def apply_settings_dict(self, settings_dict: Dict[CustomAttribute, Any]):
        for attribute_name, value in settings_dict.items():
            try:
                self.set_model_attribute_value(attribute_name, value)
            except MissingLimbModelAttributeError as e:
                LOGGER.warning(str(e))

        # color is not stored and has to be updated from side value (if any).
        side = settings_dict.pop(AttributeRegistry.SIDE, None)
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.set_model_attribute_value(AttributeRegistry.COLOR, color)
