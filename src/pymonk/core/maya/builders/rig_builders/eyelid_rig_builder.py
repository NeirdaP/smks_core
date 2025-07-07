import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.maya.nodes.attributes.connections import connect_attributes
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_limbs_of_build_type)

from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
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

        if len(eyes) != 1:
            raise RuntimeError(f'Expected exactly 1 eye, got: {eyes}')
        self._create_fk_anim_connected_nulls()

    # endregion

    # region Private Methods
    def _create_fk_chain_anim(self):
        fk_anims = self.limb.fk_anims
        fk_anim_nulls = self.limb.fk_anim_nulls

        last_fk_anim_nulls_str = str(fk_anim_nulls[-1])
        last_fk_anim_nulls_matrix = get_world_matrix(last_fk_anim_nulls_str)
        chain_anim_position = get_projected_position(*fk_anim_nulls[-2:])
        matrix = get_matrix_from_position(
                chain_anim_position, base_matrix=last_fk_anim_nulls_matrix)
        rotate_order = get_transform_rotate_order(last_fk_anim_nulls_str)

        null = self._create_null('chain', parent=fk_anim_nulls[0],
                                 rotate_order=rotate_order,
                                 matrix=matrix)
        parent_controller = pm.controller(self.parent.fk_anims[-1],
                                          q=True, parent=True)
        scale = (self.limb.base_guide_joint.radius.get() * .333, ) * 3
        self.fk_chain_anim = self._create_anim(
            'chain', parent=null, scale=scale, color=self.limb.ik_color,
                shape_preset=ShapePreset.SPHERE,
                parent_anim=parent_controller,
                rotate_order=rotate_order,
                matrix=matrix)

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
