import smks_core.utils.maya.attributes.add
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.base_rig_builder import \
    BaseRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum


class FkRigBuilder(BaseRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, pymel_limb, limb_settings):
        super(FkRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _init_attributes(self):
        # self.pymel_limb.add_enum_attr(AttributesEnum.FK)
        self.pymel_limb.add_attr('double', AttributesEnum.FK, keyable=False)

    def build(self):
        self._pre_build()
        self._init_attributes()
        self._create_groups()
        self._create_skin_joints()
        self._create_anims()
        self._create_or_update_limb_anim_set()
        self._post_build()

    def delete(self):
        pass
