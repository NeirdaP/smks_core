from typing import List

import pymel.core as pm

from smks_core.src.exceptions import AttributeNameError

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.duplicate import duplicate_attribute
from smks_core.src.maya.nodes.attributes.enums import ExtendedAttributeType
from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.exceptions.builders import MissingFollowerError
from smks_core.src.pymonk.core.exceptions.limb_models import (
    MissingLimbModelAttributeError)
from smks_core.src.pymonk.core.maya.limb_tools import get_limb_followers
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb


class ChestRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """

    # region Properties
    @property
    def fk_anim(self):
        return self.limb.fk_anims[0]
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        # self._pre_build()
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
        # self._post_build()
    # endregion

    # region Private Methods
    def _connect_follower_stretch_attribute(self, follower: MayaLimb,
                                            attributes: List[LimbAttribute]):
        fk_anim = self.fk_anim
        add_attr(fk_anim, ExtendedAttributeType.SEPARATOR, follower.type)
        for custom_attribute in attributes:
            try:
                pymel_limb_attr = follower.attribute.get(custom_attribute)
            except MissingLimbModelAttributeError:
                continue
            try:
                attr = duplicate_attribute(pymel_limb_attr, fk_anim)
            except AttributeNameError as e:
                attr = pm.PyNode(f'{fk_anim}.{custom_attribute}')
            # follower.connect_attr(attr, attr_name)
            follower.elements.connect.connect_attr(attr, custom_attribute)

    def _connect_followers_stretch_attributes(self):
        """
        Get the list of stretch control attributes from AttributesEnum,
        and for each follower of self.pymel_limbs, duplicate those attributes
        from follower to self.fk_anim and then connects them backward,
        from self.fk_anim.attr to follower.attr.
        """
        followers = self.followers
        if not followers:
            raise MissingFollowerError(f'Expected at least one follower for'
                                       f' {self.limb}, got: {followers}.')
        attributes = list(LimbAttribute.STRETCH_ATTRIBUTES)
        attributes.remove(LimbAttribute.STRETCH_AMOUNT)
        attributes.append(LimbAttribute.VOLUME_PRESERVATION_AMOUNT)

        for follower in self.followers:
            self._connect_follower_stretch_attribute(follower, attributes)
    # endregion
