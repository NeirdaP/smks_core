import json
from typing import List

import pymel.core as pm
from maya import cmds

from smks_core.logging import LOGGER, get_

from smks_core.maya.attributes.add import add_attr
from smks_core.pymonk.builders.tools import is_multi_attribute, delete_attr

from smks_core.pymonk.enums.pymonk_enum import PymonkEnum
from smks_core.pymonk.exceptions import (MissingPymelLimbAttributeError,
                                         PymelLimbMultiAttributeError, )

from smks_core.pymonk.limbs.maya_limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import (
    MultiAttr)
from smks_core.pymonk.limbs.maya_limbs._maya_limb_hierarchy_manager import (
    _MayaLimbHierarchyManager)
from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators\
    import unlock_model
from smks_core.python.lists import print_list


class _MayaLimbAttributeManager(_MayaLimbHierarchyManager):
    """
    Class that controls a Maya PymelLimb's hierarchy (considered a model)
    """
    @staticmethod
    def _add_model_attribute(item, model_attribute):
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        :param model_attribute:
        :type model_attribute: ModelAttribute
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        assert (isinstance(model_attribute, ModelAttribute)), \
            f'Expected an AttributeModel, got: {model_attribute} (type: ' \
            f'{type(model_attribute)})'
        attr_type = model_attribute.attribute_type
        assert attr_type, f'Expected an attr_type, got: {attr_type}.'
        attr_name = str(model_attribute)
        kwargs = model_attribute.get_kwargs()
        new_attr = add_attr(item, attr_type, attr_name, **kwargs)
        return new_attr

    @unlock_model
    def add_limb_attribute(self, model_attribute):
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        :param model_attribute:
        :type model_attribute: ModelAttribute
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        # self._init_limb_settings()
        limb_settings = self.limb_settings
        try:
            dv = getattr(limb_settings, model_attribute)
            if dv is not None:
                model_attribute.dv = dv
        except AttributeError as e:
            LOGGER.debug(str(e))
        new_attr = self._add_model_attribute(self.model, model_attribute)
        new_attr_dv = pm.addAttr(new_attr, q=True, dv=True)
        return new_attr

    def add_attribute(self, attribute_model):
        """
        Add a new attribute to the MayaLimbModel. New attribute's type
        depends on given attribute_model's properties.
        :return: pymel instance of an attribute
        :rtype: pm.Attribute
        """
        self.add_limb_attribute(attribute_model)
        return self.get_attribute(attribute_model)

    def __init__(self):
        super().__init__()
        self._limb_settings = None

    def get_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Maya Attribute of self.pymel_limb
        :rtype: pm.Attribute
        """
        # return self.model.get_attribute(attribute_name)
        try:
            return self.get_any_attribute(self.model, attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingPymelLimbAttributeError(str(e))

    def get_full_attribute_name(self, attribute_name) -> str:
        if '.' in attribute_name:
            raise ValueError(f'Expected an attribute_name without any ".", '
                             f'got: {attribute_name}.')
        return f'{self.model.name()}.{attribute_name}'

    def set_side(self, side, lock=False):
        if side.lower() == 'explicit_center':
            side = PymonkEnum.CENTER
        self.model.side.set(lock=False)
        self.model.side.set(str(side).capitalize(), lock=lock)

    @unlock_model
    def set_attribute(self, attr_name, value):
        """
        Set self.pymel_limbs's attribute with given attr_name to given value.
        :param attr_name: name of a PymelLimb attribute
        :type attr_name: str
        :param value: new value of the attribute
        :type value: Any (bool, int, list, tuple)
        """
        # Setting side differently than the rest
        if attr_name == Ae.SIDE and isinstance(value, str):
            value = value.capitalize()
            self.set_side(value, lock=True)
        else:
            attr = self.get_attribute(attr_name)
            connections = pm.listConnections(attr, d=False, s=True, p=True)
            if not connections:
                attr.set(lock=False)
                attr.set(value, lock=True)

    def set_radius(self, radius):
        self.set_attribute('radius', radius)

    def set_graph_position(self, graph_position):
        self.set_attribute(Ae.GRAPH_POSITION, graph_position)

    @staticmethod
    def get_serialized_builder_names(conditional_builder_tuples):
        serialized_builder_names = json.dumps(conditional_builder_tuples)
        return serialized_builder_names

    def set_guide_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.GUIDE_BUILDER_NAMES, serialized_builder_names)

    def set_mod_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.MOD_BUILDER_NAMES, serialized_builder_names)

    def set_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.RIG_BUILDER_NAMES, serialized_builder_names)

    def set_post_rig_builder_names(self, names):
        serialized_builder_names = self.get_serialized_builder_names(names)
        self.set_attribute(Ae.POST_RIG_BUILDER_NAMES, serialized_builder_names)

    @staticmethod
    def get_any_attribute(node, attribute_name):
        """
        :param node: maya node
        :type node:
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: Pymel Attribute
        :rtype: pm.Attribute
        """
        return pm.Attribute(f'{node}.{attribute_name}')

    def get_attribute_value(self, attribute_model):
        model = self.model
        # assert [[None, 'HeadGuideBuilder']]
        if attribute_model == Ae.SIDE:
            return self.side
        else:
            attribute = self.get_attribute(attribute_model)
            output = attribute.get()
            # Filter Vector class returned by Pymel on get float3 attributes
            return output.get() if isinstance(output, pm.dt.Vector) else output

    @unlock_model
    def delete_attr(self, attribute_name: str):
        """

        Args:
            attribute_name:

        Returns:

        """
        attr = self.get_full_attribute_name(attribute_name)
        delete_attr(attr)

    def _unparent_connected_limb_models(
            self, connected_elements: List[str])  -> List[str]:
        LOGGER.info('Un-parenting connected limb models.')
        print_list(connected_elements, 'connected_elements')

        non_limb_model_connected_elements = []
        connected_node = connected_elements[-1:]
        LOGGER.info(f'connected_node: {connected_node}')
        children = cmds.listRelatives(connected_node) or []
        for child in children:
            LOGGER.info(f'{get_(1)}- {child}')

            child_attr = f'{child}.{Ae.LIMB_PART_TYPE}'
            if cmds.objExists(child_attr):
                connections = cmds.listConnections(child_attr,
                                                   source=True) or []
                if connections:
                    child_limb = connections[0]
                    LOGGER.info(f'{get_(2)}child_limb: {child_limb}')
                    if child_limb != self:
                        LOGGER.info(f'{get_(2)}child_limb: {child_limb} != '
                                    f'self {self}.Un-parenting it.')
                        pm.parent(child, w=True)
                    else:
                        LOGGER.info(f'{get_(2)}child_limb: {child_limb} == '
                                    f'self {self}.')
        return non_limb_model_connected_elements




    @unlock_model
    def reset_multi_attr(self, attribute_name):
        """
        reset an attribute from a limbs loc. Deletes all the connections and
        reset the list
        Args:
            attribute_name: name of the attribute to reset

        Returns:

        Raises:
            MissingPymelLimbAttributeError: if attribute doest nos exist.
            PymelLimbMultiAttributeError: if attribute is not a multi attr.

        """
        LOGGER.info(f'Resetting multi attribute {attribute_name}.')
        attr = self.get_full_attribute_name(attribute_name)
        LOGGER.info(f'attr: {attr}')

        if not cmds.objExists(attr):
            raise MissingPymelLimbAttributeError(f'attr: {attr} does not '
                                                 f'exist.')

        # check if attribute is a multi attribute
        if not is_multi_attribute(attr):
            raise PymelLimbMultiAttributeError(f'attr: {attr} is not a multi '
                                               f'attribute.')

        LOGGER.debug(f'Deleting {attr}...')
        delete_attr(attr)

        self.add_attribute(MultiAttr(attribute_name, keyable=False))
