import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.nodes import NodeType
from smks_core.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)

from smks_core.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties\
    import item_limb_property
from smks_core.maya.rigging.shapes.presets.config import ShapePreset
from smks_core.maya.rigging.smart_create import get_matrix_from_position
from smks_core.maya.xforms.pymel import get_projected_position


class FkChainRigBuilder(FkRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    fk_chain_anim = item_limb_property(Ae.FK_CHAIN_ANIM, None)

    @property
    def fk_chain_connected_anim_nulls(self):
        return self.get_elements(Ae.FK_CHAIN_CONNECTED_ANIM_NULLS)

    @property
    def fk_chain_connected_skin_nulls(self):
        return self.get_elements(Ae.FK_CHAIN_CONNECTED_SKIN_NULLS)

    def _create_fk_anim_connected_nulls(self):
        fk_anim_nulls = self.fk_anim_nulls
        fk_anims = self.fk_anims

        fk_anim_nulls_amount = len(fk_anim_nulls)
        fk_anims_amount = len(fk_anims)
        assert fk_anim_nulls_amount == fk_anims_amount, (
            f'Expected as many fk_anim_nulls as fk_anims, got: '
            f'{fk_anim_nulls_amount}, {fk_anims_amount}.')
        for i, (fk_anim_null, fk_anim) in enumerate(
                zip(fk_anim_nulls, fk_anims)):
            fk_anim_parent = fk_anim.getParent()
            assert fk_anim.getParent() == fk_anim_null, (
                f'Expected that fk_anim {fk_anim}\'s parent be fk_anim null: '
                f'{fk_anim_null}, got: {fk_anim_parent}.')
            kwargs = {'matrix': pm.xform(fk_anim, q=True, ws=True,
                                         matrix=True),
                      'parent': fk_anim_null}

            name = f'{i + 1}_fk_chain_connected_anim'
            fk_chain_connected_anim_null = self._create_null(name, **kwargs)
            self.connect_multi_element(
                fk_chain_connected_anim_null, Ae.FK_CHAIN_CONNECTED_ANIM_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)
            fk_anim.setParent(fk_chain_connected_anim_null)

    def _create_fk_chain_anim(self):
        fk_anims = self.fk_anims
        fk_anim_nulls = self.fk_anim_nulls

        last_fk_anim_nulls_matrix = pm.xform(fk_anim_nulls[-1], q=True,
                                             ws=True, matrix=True)
        chain_anim_position = get_projected_position(*fk_anim_nulls[-2:])
        chain_anim_matrix = get_matrix_from_position(
            chain_anim_position, base_matrix=last_fk_anim_nulls_matrix)
        kwargs = {'matrix': chain_anim_matrix}
        null = self._create_null('chain', parent=fk_anim_nulls[0],
                                 **kwargs)
        parent_controller = pm.controller(self.parent.fk_anims[-1],
                                          q=True, parent=True)
        scale = (self.base_guide_joint.radius.get() * .333, ) * 3
        self.fk_chain_anim = self._create_anim(
            'chain', parent=null, scale=scale,
                shape_preset=ShapePreset.SPHERE,
            parent_controller=parent_controller, **kwargs)
        # set_color(self.fk_chain_anim, self.ik_color)
        self._set_anim_color(self.fk_chain_anim, self.ik_color)
        offset_visibility_attr = self._add_model_attribute(self.fk_chain_anim,
                                                         Ae.OFFSET_VISIBILITY)
        for fk_anim in fk_anims:
            for fk_anim_shape in fk_anim.getShapes():
                self._connect_attr(offset_visibility_attr, fk_anim_shape.v)

    def _connect_fk_anim_nulls(self):
        anim_nulls = self.fk_chain_connected_anim_nulls

        for null in anim_nulls:
            self.fk_chain_anim.t.connect(null.t)
            self.fk_chain_anim.r.connect(null.r)
            self.fk_chain_anim.s.connect(null.s)

        if self.rig_mode_is_connection:
            skin_nulls = self.fk_chain_connected_skin_nulls
            anim_amount = len(anim_nulls)
            skin_amount = len(skin_nulls)
            assert anim_amount == skin_amount, ('Expected same amount for '
                                                'anim_nulls and skin_nulls, '
                                                f'got: {anim_amount}, '
                                                f'{skin_amount}.')
            for anim_null, skin_null in zip(anim_nulls, skin_nulls):
                LOGGER.info(f'Connecting anim_null: {anim_null} > ...')
                LOGGER.info(f'into > skin_null: {skin_null}.')
                anim_null.t.connect(skin_null.t)
                anim_null.r.connect(skin_null.r)
                anim_null.s.connect(skin_null.s)

        self.fk_chain_anim.t.set(lock=True)  # disable translates (JOBS)


    def build(self):
        amount = len(self.fk_anim_nulls)
        assert amount > 1, (f'Expected at least two fk_anim_nulls, got: '
                            f'{amount}.')
        self._create_fk_anim_connected_nulls()
        self._create_fk_chain_anim()
        self._connect_fk_anim_nulls()
        self._create_or_update_limb_anim_set(
            anim_type_attributes=(Ae.FK_ANIMS,))
