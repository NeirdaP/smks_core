from typing import Any, List

import pymel.core as pm
from pymel.core import Attribute
from pymel.internal.factories import virtualClasses

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute

from smks_core.src.maya.nodes.xforms.joints.joints import get_joint_type_index
from smks_core.src.maya.pymel.virtual_instances.custom import CustomPymelJoint

from smks_core.src.pymonk.core.maya.maya_limb_models.constants import (ID_ATTR,
                                                                       ID_ATTR_TYPE)
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import unlock
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute


class MayaLimbModel(CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limbs.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLimb specific
    _jointClassID = ID_ATTR

    @staticmethod
    def add_attr(node, custom_attribute: CustomAttribute):
        attribute_type = custom_attribute.attribute_type
        min_value = custom_attribute.min_value
        max_value = custom_attribute.max_value
        keyable = custom_attribute.keyable
        if keyable is None:
            raise ValueError(f'Expected an int keyable value'
                             f' for {custom_attribute}, '
                             f'got: {keyable}.')
        return add_attr(node, attribute_type, custom_attribute,
                        min_value=min_value, max_value=max_value,
                        keyable=keyable)

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, new_node, **kwargs: dict):
        """
        Mimics ModelLoc's _postCreateVirtual and add more attributes
        Args:
            new_node (MayaLimbModel): New Virtual Instance node
            **kwargs: keyword arguments to be passed on to the Pymel creation
        """
        # CustomPymelJoint ID attribute creation
        new_node.addAttr(cls._jointClassID, at=ID_ATTR_TYPE, dv=True)
        new_node.setAttr(cls._jointClassID, lock=True)
        for attr_name in LimbAttribute.CREATION_ATTRIBUTES:
            cls.add_attr(new_node, attr_name)

    # def get_attribute(self, attribute_name: str) -> Attribute:
    #     """
    #     Args:
    #         attribute_name: attribute name
    #
    #     Returns:
    #         a Pymel Attribute of self
    #
    #     Raises:
    #         MissingPymelLimbAttributeError: if attribute does not exist
    #     """
    #     try:
    #         return self.get_any_attribute(self, attribute_name)
    #     except pm.MayaAttributeError as e:
    #         LOGGER.debug(str(e))
    #         raise MissingLimbModelAttributeError(str(e))

    def set_maya_joint_type_label(self, new_type: str):
        """
        Synchronize maya joint type label built in attribute's value with
        given new limb_type and update otherType attribute if given new_type
        does not exist in the builtin enum list and get_joint_type_index
        function returns index 18.
        Args:
            new_type: Pymonk limbs type (in lower snake case).

        Raises:
            NameError: if the first character of new_type is not lower case.
        """
        if new_type[0].isupper():
            raise NameError(f'Expected lower case new_type, got {new_type}.')
        index = get_joint_type_index(new_type)
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    @unlock
    def add_limb_attribute(self, attribute_model: CustomAttribute,
                           dv: Any=None) -> Attribute:
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        WARNING: Duplicate of MayaLimbAttributesManager.add_limb_attribute
        method.
        Args:
            attribute_model:
            dv: default value

        Returns: Newly created Pymel attribute.
        """
        assert (isinstance(attribute_model, CustomAttribute)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        attr_type = attribute_model.attribute_type
        assert attr_type, f'Expected an attr_type, got: {attr_type}.'
        kwargs = attribute_model.get_kwargs()
        if dv:
            kwargs['dv'] = dv
        return add_attr(self, attr_type, str(attribute_model), **kwargs)

    def get_side_name(self) -> str:
        """
        Returns:
            Enum label associated with current side enum index (Left, Right,
            Center, None)

        """
        enum_dict = self.side.getEnums()
        current_index = self.side.get()
        side_name = enum_dict.get(current_index)
        return side_name.lower() if side_name != 'None' else None

    @property
    def is_sided(self) -> bool:
        return self.side.get() in (1, 2)

    @unlock
    def set_parent(self, new_parent):
        raise DeprecationWarning(
                'Please use maya_limb_model_hierarchy.parent_limb_models() '
                'function instead.')
        LOGGER.info(f'Parenting {self} to new_parent {new_parent}...')
        self.setParent(new_parent)

    def get_children(self, ad: bool=False) -> List['MayaLimbModel']:
        return pm.listRelatives(self, type=MayaLimbModel,
                                     allDescendents=ad)

    # def get_guide_joints(self):
    #     return self.get_connected_elements(Ae.GUIDE_JOINTS)

    # @property
    # def ik_handles(self):
    #     return self.get_connected_elements(Ae.IK_HANDLES)

    # @property
    # def ik_handle_null(self):
    #     return self.limb.elements.get_single(Ae.IK_HANDLE_NULL)


virtualClasses.register(MayaLimbModel, nameRequired=False)
