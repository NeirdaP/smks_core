import pymel.core as pm

from smks_core.exceptions import AttributeNameError

from smks_core.logging import LOGGER, Indent

from smks_core.maya.nodes.attributes.add import add_attr
from smks_core.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.maya.nodes.attributes.enums import ExtendedAttributeType

from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.pymonk.exceptions import MissingLimbModelAttributeError
from smks_core.pymonk.maya.maya_limbs.maya_limb_tools import get_limb_followers


class ChestRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, limb):
        super().__init__(limb)

    def _connect_followers_stretch_attributes(self):
        """
        Get the list of stretch control attributes from AttributesEnum,
        and for each follower of self.pymel_limbs, duplicate those attributes
        from follower to self.fk_anim and then connects them backward,
        from self.fk_anim.attr to follower.attr.
        """
        followers = get_limb_followers(self.limb)
        assert followers, f'Expected followers for {self}, got: {followers}.'

        ind = Indent(0)
        fk_anim = self.limb.fk_anims[0]
        LOGGER.debug('Connecting followers...')
        attributes = list(LimbAttribute.STRETCH_ATTRIBUTES)
        attributes.remove(LimbAttribute.STRETCH_AMOUNT)
        attributes.append(LimbAttribute.MASS_COMP_AMOUNT)

        for i, follower in enumerate(followers):
            add_attr(fk_anim, ExtendedAttributeType.SEPARATOR, follower.type)
            LOGGER.debug(f'{ind.nt(1)}- {i}: {follower}')
            for attr_name in attributes:
                LOGGER.debug(f'{ind.nt(2)}- {attr_name}')
                try:
                    pymel_limb_attr = follower.get_attribute(attr_name)
                except MissingLimbModelAttributeError:
                    continue
                try:
                    attr = duplicate_attribute(pymel_limb_attr, fk_anim)
                except AttributeNameError as e:
                    attr = pm.PyNode(f'{fk_anim}.{attr_name}')
                    LOGGER.debug(f'{e} Connecting existing attribute {attr}.')
                follower.connect_attr(attr, attr_name)

    def build(self):
        self._pre_build()
        self._init_attributes()
        self._create_groups()
        self._create_skin_joints()
        LOGGER.info(f'Creating {self} anims...')
        self._create_anims()

        followers = get_limb_followers(self.limb)
        if followers:   # TODO replace followers with spine parent
            self._connect_followers_stretch_attributes()
            self._constrain_parent_last_bend_extreme_anim_null()
        self._create_or_update_limb_anim_set()
        self._post_build()
