from typing import TypeVar

from smks_core.logging import LOGGER
from smks_core.pymonk.limbs.base_limb_extension import BaseLimbExtension

from smks_core.pymonk.limbs.settings.limb_exceptions import (
    LimbModelError)
from smks_core.pymonk.limbs.settings.tools import get_default_limb_settings

from smks_core.pymonk.exceptions.limbs.limb import \
    MissingBuildTypeAttributeError
from smks_core.pymonk.exceptions.limb_models import \
    MissingLimbModelAttributeError
from smks_core.pymonk.maya.limb_attributes import LimbAttribute


# Define a type variable that is bound to MayaLimbProperties or any subclass
MAYA_LIMB = TypeVar('MAYA_LIMB', bound='ExtendedMayaLimb')


class ExtendedMayaLimb(BaseLimbExtension):
    """
    Class that controls a Maya PymelLimb (considered a models)
    """

    @classmethod
    def _get_ik_leader_recursive(cls, limb) -> MAYA_LIMB:
        """
        Recursively seek, bottom up, and return the top ik chain leader limbs
        or ik attribute which is identified as the first MayaLimbModel with a
        True, add_ik attribute value, and a parent with a False add_ik
        attribute value.
        Args:
            limb: ExtendedMayaLimb instance.

        Returns:
            top ik chain leader limbs or ik attribute.

        """
        parent_limb = limb.parent
        if not parent_limb.add_ik and limb.add_ik:
            return limb
        else:
            return cls._get_ik_leader_recursive(parent_limb)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def __repr__(self):
        return f'{self.__class__.__name__}({self.model})'

    def _init_from_model(self):
        """
        Returns:
            True if limb follows self, or False.
        """
        model = self.model
        if not model:
            raise LimbModelError(f'Expected a MayaLimbModel, got: {model}.')

        try:
            build_type = self.type
            limb_label = self.limb_label
            # build_type = cmds.getAttr(f'{model}.{Ar.BUILD_TYPE}')
            # limb_label = cmds.getAttr(f'{model}.otherType')
            self.limb_settings = get_default_limb_settings(build_type=build_type,
                                                           limb_label=limb_label)
        except ValueError as e:
            LOGGER.error(f'{e}')

            raise MissingBuildTypeAttributeError(f'{e}')

        result = f'{limb.model}' in self.follower_names
        return result


    @property
    def recursive_child_anims(self):
        recursive_anims = self.anims
        children = self.children
        if not children:
            return recursive_anims
        else:
            for child in children:
                LOGGER.info(f'    - {child}')
                recursive_anims += child.recursive_child_anims
            return recursive_anims

    @property
    def ik_leader(self):
        return self._get_ik_leader_recursive(self)

    def actorize_msh_grp(self, mode=None):
        """
        Find a RigBuilder holding an actorize_msn_grp attribute (usually a
        RootRigBuilder) and execute it as a method.
        """
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.actorize_msh_grp(mode=mode)

    def unactorize_msh_grp(self):
        for builder in self.rig_builders:
            if hasattr(builder, 'actorize_msh_grp'):
                builder.unactorize_msh_grp()

    def _connect_anims(self, anims, pymonk_type):
        for anim in anims:
            self.connect_multi_element(anim, pymonk_type)

    def connect_anims(self, anims, pymonk_type):
        self._connect_anims(anims, pymonk_type)
