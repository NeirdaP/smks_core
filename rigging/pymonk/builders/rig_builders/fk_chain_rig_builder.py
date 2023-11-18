import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.display import set_color

from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.rigging.smart_create import get_matrix_from_position
from smks_core.utils.maya.xforms import get_projected_position


class FkChainRigBuilder(FkRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    fk_chain_anim = item_limb_property(Ae.FK_CHAIN_ANIM, None)

    @property
    def fk_chain_connected_nulls(self):
        return self.get_elements(Ae.FK_CHAIN_CONNECTED_NULLS)

    def _create_fk_anim_connected_nulls(self):
        LOGGER.info('fk_anim_nulls:')
        fk_anim_nulls = self.fk_anim_nulls
        fk_anims = self.fk_anims

        fk_anim_nulls_amount = len(fk_anim_nulls)
        fk_anims_amount = len(fk_anims)
        assert fk_anim_nulls_amount == fk_anims_amount, (
            f'Expected as many fk_anim_nulls as fk_anims, got: '
            f'{fk_anim_nulls_amount}, {fk_anims_amount}.')
        for i, (fk_anim_null, fk_anim) in enumerate(
                zip(fk_anim_nulls, fk_anims)):
            LOGGER.info(f'    - fk_anim_null: {fk_anim_null}')
            LOGGER.info(f'    - fk_anim: {fk_anim}')
            fk_anim_parent = fk_anim.getParent()
            assert fk_anim.getParent() == fk_anim_null, (
                f'Expected that fk_anim {fk_anim}\'s parent be fk_anim null: '
                f'{fk_anim_null}, got: {fk_anim_parent}.')
            kwargs = {'matrix': pm.xform(fk_anim, q=True, ws=True, matrix=True),
                      'parent': fk_anim_null}
            fk_chain_connected_null = self._create_null(
                f'{i}_fk_chain_connected', **kwargs)
            self.connect_multi_element(
                fk_chain_connected_null, Ae.FK_CHAIN_CONNECTED_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)
            fk_anim.setParent(fk_chain_connected_null)

    def _create_fk_chain_anim(self):
        fk_anims = self.fk_anims
        fk_anim_nulls = self.fk_anim_nulls

        last_fk_anim_nulls_matrix = pm.xform(fk_anim_nulls[-1], q=True, ws=True,
                                             matrix=True)
        chain_anim_position = get_projected_position(*fk_anim_nulls[-2:])
        chain_anim_matrix = get_matrix_from_position(
            chain_anim_position, base_matrix=last_fk_anim_nulls_matrix)
        kwargs = {'matrix': chain_anim_matrix}
        null = self._create_null('chain', parent=fk_anims[-1],
                                 **kwargs)
        parent_controller = pm.controller(self.parent.fk_anims[-1],
                                          q=True, parent=True)
        self.fk_chain_anim = self._create_anim(
            'chain', parent=null, shape_preset=ShapePresets.SPHERE,
            parent_controller=parent_controller, **kwargs)
        ik_color = PymonkEnum.SIDE_TO_COLOR_IK.get(self.side)
        set_color(self.fk_chain_anim, ik_color)
        offset_visibility_attr = self._add_model_attribute(self.fk_chain_anim,
                                                         Ae.OFFSET_VISIBILITY)
        for fk_anim in fk_anims:
            for fk_anim_shape in fk_anim.getShapes():
                self._connect_attr(offset_visibility_attr, fk_anim_shape.v)

    def _connect_fk_anim_nulls(self):
        for null in self.fk_chain_connected_nulls:
            pm.connectAttr(self.fk_chain_anim.t, null.t)
            pm.connectAttr(self.fk_chain_anim.r, null.r)
            pm.connectAttr(self.fk_chain_anim.s, null.s)


    def build(self):
        amount = len(self.fk_anim_nulls)
        assert amount > 1, (f'Expected at least two fk_anim_nulls, '
                            f'got: {amount}.')
        self._create_fk_anim_connected_nulls()
        self._create_fk_chain_anim()
        self._connect_fk_anim_nulls()
        self._create_or_update_limb_anim_set(
            anim_type_attributes=(Ae.FK_ANIMS,))
