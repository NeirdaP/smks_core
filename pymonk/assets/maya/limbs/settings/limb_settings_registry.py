from typing import Tuple, List, Dict, Type, Optional

from maya import cmds

from smks_core.logging import LOGGER
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import \
    AttributeRegistry
from smks_core.pymonk.assets.maya.limbs.models.maya_limb_model import (
    MayaLimbModel)

from smks_core.pymonk.assets.maya.limbs.settings.body_limbs import (
    BODY_LIMB_TYPES as _BODY_LIMB_TYPES)
from smks_core.pymonk.assets.maya.limbs.settings.facial_limbs import (
    FACIAL_LIMB_TYPES as _FACIAL_LIMB_TYPES)
from smks_core.pymonk.assets.maya.limbs.settings.limb_settings import (
    LimbSettings)
from smks_core.pymonk.assets.maya.limbs.settings.other_limbs import (
    OTHER_LIMB_TYPES as _OTHER_LIMB_TYPES)
from smks_core.pymonk.assets.maya.limbs.settings.side_limb_settings import (
    SideLimbSettings)
from smks_core.python.lists import get_list_as_string
from smks_core.python.object_types import check_type


class LimbSettingsRegistry:
    """
    Centralized Registry class for different types of limb settings.
    Provides methods for retrieving, categorizing, and validating limb settings
    by name, type, or index.
    """
    @classmethod
    def _body_limb_types(cls) -> List[Type[LimbSettings]]:
        return [_ for _ in _BODY_LIMB_TYPES]

    @classmethod
    def _facial_limb_types(cls) -> List[Type[LimbSettings]]:
        return [_ for _ in _FACIAL_LIMB_TYPES]

    @classmethod
    def _other_limb_types(cls) -> List[Type[LimbSettings]]:
        return [_ for _ in _OTHER_LIMB_TYPES]

    @classmethod
    def limb_types(cls) -> List[Type[LimbSettings]]:
        """
        Returns:
            every limbs type name
        """
        limb_types = []
        limb_types += cls._body_limb_types()
        limb_types += cls._facial_limb_types()
        limb_types += cls._other_limb_types()
        return limb_types

    @classmethod
    def body_limb_type_names(cls) -> List[str]:
        return [limb_type.get_build_type()
                for limb_type in cls._body_limb_types()]

    @classmethod
    def facial_limb_type_names(cls) -> List[str]:
        return [limb_type.get_build_type()
                for limb_type in cls._facial_limb_types()]

    @classmethod
    def other_limb_type_names(cls) -> List[str]:
        other_limb_types = cls._other_limb_types()
        LOGGER.info(f'other_limb_types: {other_limb_types}')
        for limb_type in other_limb_types:
            LOGGER.info(f'limb_type: {limb_type}')
            LOGGER.info(f'limb_type.limb_type(): {limb_type.get_build_type()}')
        return [limb_type.get_build_type() for limb_type in other_limb_types]

    @classmethod
    def non_custom_type_names(cls) -> List[str]:
        """
        Returns:
            String representation of all non-custom limb types
        """
        return cls.body_limb_type_names() + cls.facial_limb_type_names()

    @classmethod
    def limb_type_names(cls) -> List[str]:
        """
        Returns:
            String representation of all limb types
        """
        return cls.non_custom_type_names() + cls.other_limb_type_names()

    @classmethod
    def _validate_limb_type(cls, limb_type: str):
        """
        TODO - Remove or Use somewhere later
        Helper method to check limb type validity and raise errors if not
        found.
        """
        limb_type_names = cls.limb_type_names()
        if limb_type not in limb_type_names:
            valid_names = get_list_as_string(limb_type_names)
            raise ValueError(f'Invalid limb type \'{limb_type}\'. '
                             f'Valid names: {valid_names}.')

    @classmethod
    def is_body_limb_type(cls, limb_type: str) -> bool:
        return limb_type in cls.body_limb_type_names()

    @classmethod
    def is_facial_limb_type(cls, limb_type: str) -> bool:
        return limb_type in cls.facial_limb_type_names()

    @classmethod
    def is_custom_limb_type(cls, limb_type: str) -> bool:
        """Returns whether the specified limb type is a custom type."""
        return limb_type in cls.other_limb_type_names()

    @classmethod
    def get_names(cls):
        return (cls.body_limb_type_names() +
                cls.facial_limb_type_names() +
                cls.other_limb_type_names())

    @classmethod
    def type_name_to_type(cls) -> Dict:
        type_name_to_type_dict = {_.get_build_type(): _ for _ in
                                  cls.limb_types()}
        return type_name_to_type_dict

    @classmethod
    def get_limb_settings(cls, build_type: str,
                          limb_label: Optional[str] = None) -> LimbSettings:
        """
        Retrieves a LimbSettings instance based on its name, optionally
        specifying a build_type if limb_type is non-custom.
        Args:
            build_type: build_type.
            limb_label: limb type name (used with joint's otherType attribute)

        Returns:
            LimbSettings instance matching the specified name.
        """
        check_type(build_type, str, 'build_type')
        build_type = build_type.lower()  # force lower case

        LOGGER.info(f'Getting type from build_type name: {build_type}...')
        type_name_to_type_dict = cls.type_name_to_type()

        limb_settings_class = type_name_to_type_dict[build_type]
        LOGGER.info(f'limb_settings_class: {limb_settings_class}...')

        non_custom_type_names = cls.non_custom_type_names()
        if build_type in non_custom_type_names:
            limb_settings = limb_settings_class()
        else:
            LOGGER.info(f'limb_label: {limb_label}')
            LOGGER.info(f'build_type: {build_type}')
            if not limb_label:
                raise ValueError(f'Expected a label, got: {limb_label}')
            limb_settings = limb_settings_class(limb_label)

        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected LimbSettings, got {limb_settings} of '
                            f'type: {type(limb_settings)}.')

        LOGGER.info(f'limb_settings: {limb_settings}...')
        return limb_settings

    @classmethod
    def get_from_index(cls, index: int) -> LimbSettings:
        """Retrieve a LimbSettings instance by its index."""
        try:
            return cls.limb_types()[index]()
        except IndexError:
            raise IndexError(f"Index {index} is out of range for available "
                             f"limb types.")

    @classmethod
    def get_name_from_index(cls, index):
        print(f'Returning Setting name at index: {index}...')
        for i, _type in enumerate(cls.limb_types()):
            print(f'{i} {_type}...')
        return cls.limb_type_names()[index]

    @staticmethod
    def get_limb_label_from_model(model: MayaLimbModel):
        return cmds.getAttr(f'{model}.otherType')

    @staticmethod
    def get_build_type_from_model(model: MayaLimbModel):
        return cmds.getAttr(f'{model}.{AttributeRegistry.BUILD_TYPE}')

    @classmethod
    def get_from_limb_model(cls, model: MayaLimbModel) -> LimbSettings:
        """
        Retrieve a LimbSettings instance based on the type specified in the
        Maya model.

        Args:
            model (MayaLimbModel): Maya model instance.

        Returns:
            LimbSettings instance based on the model's type.
        """
        limb_label = cls.get_limb_label_from_model(model)
        build_type = cls.get_build_type_from_model(model)

        return cls.get_limb_settings(build_type=build_type,
                                     limb_label=limb_label)

    @classmethod
    def is_centered(cls, limb_type: str) -> bool:
        """
        Determines if a limb type is centered, defaulting to True for
        non-SideLimbSettings.
        """
        limb_class = cls.get_limb_settings(limb_type)
        limb_instance = limb_class

        if not isinstance(limb_instance, SideLimbSettings):
            print(f'limbs type {limb_type} is centered by default.')
            return True
