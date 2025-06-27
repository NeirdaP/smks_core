from typing import Union

import pymel.core as pm
from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.attribute_types import MultiAttr
from smks_core.src.maya.nodes.attributes.custom_attribute import CustomAttribute
from smks_core.src.maya.nodes.attributes.get.pymel import (
    get_pymel_attribute_instance)
from smks_core.src.maya.nodes.attributes.utils import (delete_attr,
                                                       add_model_attribute)
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.limbs.base_limb_extension import BaseLimbExtension
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.maya.maya_limb_models.decorators import (
    unlock_limb_model)


class MayaLimbAttributeManager(BaseLimbExtension):
    def get(self, attribute_name: Union[str, LimbAttribute]) -> pm.Attribute:
        """

        Args:
            attribute_name:

        Returns:
            a Maya Attribute of the MayaLimbModel model.
        """
        try:
            return get_pymel_attribute_instance(self.limb.model,
                                                attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingLimbModelAttributeError(str(e))

    @unlock_limb_model
    def add(self, attribute: CustomAttribute):
        """
        Add a new attribute to the MayaLimbModel model and set its default
        value.
        Args:
            attribute: LimbAttribute

        Returns:
            Newly created Maya Pymel Attribute instance.
        """
        limb_settings = self.limb.settings
        if hasattr(limb_settings, attribute):
            dv = getattr(limb_settings, attribute)
            if dv is not None:
                attribute.dv = dv
        return add_model_attribute(f'{self.limb.model}', attribute)

    @unlock_limb_model
    def lock(self, attribute_name: str):
        attribute = self.get(attribute_name)
        attribute.set(lock=True)

    def get_full_attribute_name(self, attribute_name) -> str:
        if '.' in attribute_name:
            raise ValueError(f'Expected an attribute_name without any ".", '
                             f'got: {attribute_name}.')
        return f'{self.limb.model}.{attribute_name}'

    @unlock_limb_model
    def reset_multi_attr(self, attribute_name: str):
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
        attr = self.get_full_attribute_name(attribute_name)
        if not cmds.objExists(attr):
            raise MissingLimbModelAttributeError(f'attr: {attr} does not '
                                                 f'exist.')
        delete_attr(attr)
        self.add(MultiAttr(attribute_name, keyable=False))
