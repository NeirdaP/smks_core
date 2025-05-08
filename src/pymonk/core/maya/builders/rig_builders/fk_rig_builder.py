from maya import cmds
import pymel.core as pm

from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders._base_rig_builder\
    import _BaseRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.limbs.attributes.root_limb_attributes\
    import RootLimbAttribute


class FkRigBuilder(_BaseRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({LimbAttribute.FK, })

    def _init_left_handed_scale_grp(self):
        if not self.left_handed_scale_grp:
            left_handed_scale_grp = self._create_global_group(
                    'left_handed_scale', parent=self.skin_grp)
            cmds.setAttr(f'{left_handed_scale_grp}.sx', -1)
            self.root.elements.connect.single(
                    left_handed_scale_grp,
                    RootLimbAttribute.LEFT_HANDED_SCALE_GRP)

    # region Public Methods
    @log_build
    def build(self):
        # self._pre_build()
        self._init_attributes()
        self._create_groups()
        if self.is_valid_left_handed:
            self._init_left_handed_scale_grp()
        self._create_skin_joints()
        self._create_blend_skin_joints()
        self._create_anims()
        self._create_or_update_limb_anim_set()
        # self._post_build()
    # endregion

    # region Private Methods
    def _init_attributes(self):
        """Add an fk attribute to the MayaLimbModel."""
        self.limb.attribute.add(LimbAttribute.FK)

    def _create_fk_anim_connected_nulls(self):
        fk_anim_nulls = self.limb.fk_anim_nulls
        fk_anims = self.limb.fk_anims

        fk_anim_nulls_amount = len(fk_anim_nulls)
        fk_anims_amount = len(fk_anims)
        assert fk_anim_nulls_amount == fk_anims_amount, (
            f'Expected as many fk_anim_nulls as fk_anims, got: '
            f'{fk_anim_nulls_amount}, {fk_anims_amount}.')
        for i, (fk_anim_null, fk_anim) in enumerate(zip(fk_anim_nulls,
                                                        fk_anims)):
            fk_anim_parent = fk_anim.getParent()
            assert fk_anim_parent == fk_anim_null, (
                f'Expected that fk_anim {fk_anim}\'s parent be fk_anim null: '
                f'{fk_anim_null}, got: {fk_anim_parent}.')
            kwargs = {'matrix': pm.xform(fk_anim, q=True, ws=True, matrix=True),
                      'parent': fk_anim_null}

            name = f'{i + 1}_fk_chain_connected_anim'
            fk_chain_connected_anim_null = self._create_null(name, **kwargs)
            self.connect_multi(fk_chain_connected_anim_null,
                               LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS,
                               plug_name=LimbAttribute.LIMB_PART_LABEL)
            fk_anim.setParent(fk_chain_connected_anim_null)
    # endregion
