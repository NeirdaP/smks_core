import pymel.core as pm

from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.rigging.smart_create import get_matrix_from_position
from smks_core.src.maya.nodes.xforms.pymel import get_projected_position
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute


class FkChainRigBuilder(FkRigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS)

    # fk_chain_anim = item_limb_property(LimbAttribute.FK_CHAIN_ANIM, None)

    # region Public Methods
    @log_build
    def build(self):
        amount = len(self.limb.fk_anim_nulls)
        assert amount > 1, (f'Expected at least two fk_anim_nulls, got: '
                            f'{amount}.')
        self._create_fk_anim_connected_nulls()
        self._create_fk_chain_anim()
        self._connect_fk_anim_nulls()
        self._create_or_update_limb_anim_set(
            anim_type_attributes=(LimbAttribute.FK_ANIMS,))
    # endregion

    # region Private Methods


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
