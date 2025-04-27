import pymel.core as pm

from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_limbs_of_build_type)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.maya.nodes.dag.shapes.presets.enums import ShapePreset
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.maya.nodes.xforms.pymel import get_projected_position
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute


class EyelidRigBuilder(FkRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS)

    # fk_chain_anim = item_limb_property(LimbAttribute.FK_CHAIN_ANIM, None)

    # region Public Methods
    @log_build
    def build(self):
        eyes = get_limbs_of_build_type(limb_type='eye', side=self.side,
                                       increment=self.increment)
        LOGGER.info(f'eyes: {eyes}')
        raise RuntimeError('Test')
        # amount = len(self.limb.fk_anim_nulls)
        # assert amount > 1, (f'Expected at least two fk_anim_nulls, got: '
        #                     f'{amount}.')
        # self._create_fk_anim_connected_nulls()
        # self._create_fk_chain_anim()
        # self._connect_fk_anim_nulls()
        # self._create_or_update_limb_anim_set(
        #     anim_type_attributes=(LimbAttribute.FK_ANIMS,))
    # endregion

    # region Private Methods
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

    def _create_fk_chain_anim(self):
        fk_anims = self.limb.fk_anims
        fk_anim_nulls = self.limb.fk_anim_nulls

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
        scale = (self.limb.base_guide_joint.radius.get() * .333, ) * 3
        self.fk_chain_anim = self._create_anim(
            'chain', parent=null, scale=scale, color=self.limb.ik_color,
                shape_preset=ShapePreset.SPHERE,
            parent_anim=parent_controller, **kwargs)

        offset_visibility_attr = add_model_attribute(
f'{self.fk_chain_anim}', LimbAttribute.OFFSET_VISIBILITY)
        for fk_anim in fk_anims:
            for fk_anim_shape in fk_anim.getShapes():
                connect_attributes(offset_visibility_attr, fk_anim_shape.v)

    def _connect_fk_anim_nulls(self):
        for null in self.limb.fk_chain_connected_anim_nulls:
            self.fk_chain_anim.t.connect(null.t)
            self.fk_chain_anim.r.connect(null.r)
            self.fk_chain_anim.s.connect(null.s)
        self.fk_chain_anim.t.set(lock=True)  # disable translates (JOBS)
    # endregion
