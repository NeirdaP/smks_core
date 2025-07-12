import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.bounding_boxes import get_dimensions_from_transforms
from smks_core.src.maya.nodes.attributes.get.cmds import (
    get_transform_rotate_order)
from smks_core.src.maya.nodes.dg.enums import MayaDgType

from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.xforms.cmds import get_world_matrix
from smks_core.src.pymonk.core.maya.builders.decorators import log_build

from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder\
    import FkRigBuilder
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)
from smks_core.src.pymonk.core.maya.maya_limb_models.properties import (
    item_limb_property)
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs, get_children_limbs_recursive)


class HandFingersRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.add(LimbAttribute.BEND_ANIMS)

    # region Properties
    fingers_anim = item_limb_property(LimbAttribute.FINGERS_ANIM)

    @property
    def children_models(self):
        # return [child.model for child in self.limb.children]
        return self.limb.children_maya_limb_models

    @property
    def finger_children(self):
        """
        Property that checks if the object has children representing fingers or
        metacarpals.

        This property iterates through the children of the object and examines
        their rigging.
        If any child has a type containing 'finger' or 'metacarpal', the
        property returns True.
        Otherwise, it returns False.

        Returns:
            bool: True if the object has finger or metacarpal children, False
            otherwise.
        """
        for child in get_children_limbs(self.limb):
            child_type = child.build_type
            if 'finger' in child_type or 'metacarpal' in child_type:
                return True
        return False
    # endregion

    # region Public Methods
    @log_build
    def build(self):
        if self.children:
            if self.finger_children:
                self._create_fingers_anim()
                self._create_or_update_limb_anim_set(
                        (LimbAttribute.BEND_ANIMS,))
    # endregion

    # region Private Methods
    def _add_spread_attr(self, fingers_anim, fingers_null):
        fingers_anim_name = f'{fingers_anim}'
        fingers_null_name = f'{fingers_null}'
        spread_anim_attr = add_model_attribute(fingers_anim_name,
                                               LimbAttribute.SPREAD)

        spread_attr = add_model_attribute(fingers_null_name,
                                          LimbAttribute.SPREAD)
        spread_min_attr = add_model_attribute(fingers_null_name,
                                              LimbAttribute.SPREAD_MIN)
        spread_max_attr = add_model_attribute(fingers_null_name,
                                              LimbAttribute.SPREAD_MAX)

        # Remap Value
        rv = self._create_node(MayaDgType.REMAP_VALUE,
                               extra_part=f'{LimbAttribute.SPREAD}_remap')
        pm.connectAttr(spread_anim_attr, rv.inputValue)
        rv.inputMin.set(LimbAttribute.SPREAD.min_value)
        rv.inputMax.set(LimbAttribute.SPREAD.max_value)
        pm.connectAttr(spread_min_attr, rv.outputMin)
        pm.connectAttr(spread_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, spread_attr)

    def _add_cup_attr(self, fingers_anim, fingers_null):
        fingers_anim_name = f'{fingers_anim}'
        fingers_null_name = f'{fingers_null}'
        cup_anim_attr = add_model_attribute(fingers_anim_name,
                                            LimbAttribute.CUP)

        cup_attr = add_model_attribute(fingers_null_name, LimbAttribute.CUP)
        cup_min_attr = add_model_attribute(fingers_null_name,
                                           LimbAttribute.CUP_MIN)
        cup_max_attr = add_model_attribute(fingers_null_name,
                                           LimbAttribute.CUP_MAX)

        # Remap Value
        rv = self._create_node(MayaDgType.REMAP_VALUE,
                               extra_part=f'{LimbAttribute.CUP}_remap')
        pm.connectAttr(cup_anim_attr, rv.inputValue)
        rv.inputMin.set(LimbAttribute.CUP.min_value)
        rv.inputMax.set(LimbAttribute.CUP.max_value)
        pm.connectAttr(cup_min_attr, rv.outputMin)
        pm.connectAttr(cup_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, cup_attr)

    def _create_fingers_anim(self):
        # limbs = self.limb.get_children(recursive=True)
        limbs = get_children_limbs_recursive(self.limb)
        limb_models = [limb.model for limb in limbs]
        limb_models.insert(0, self.limb.model)
        LOGGER.info(f'Getting dimensions from limb_models: {limb_models}...')
        dimensions = get_dimensions_from_transforms(limb_models)
        LOGGER.info(f'dimensions: {dimensions}')
        # b_box = get_transforms_bounding_box(limb_models)
        # draw_bounding_box(b_box)
        scale = (max(dimensions), ) * 3

        # TODO - Find a better parent controller (IK/FK, both?)
        parent_controller = self.limb.fk_anims[0]
        LOGGER.info(f'parent_controller: {parent_controller}')

        parent = self.limb.children_anim_anchor
        parent_str = str(parent)
        matrix = get_world_matrix(parent_str)
        rotate_order = get_transform_rotate_order(parent_str)
        fingers_null = self._create_null('fingers',
                                         parent=parent,
                                         rotate_order=rotate_order,
                                         matrix=matrix)
        fingers_anim = self._create_anim(
                extra_part='fingers',
                shape_direction=self.limb.aim_vector,
                shape_preset=ShapePreset.SHIFTED_CUBE,
                scale=scale,
                color=self.limb.ik_color,
                parent=fingers_null,
                parent_anim=parent_controller,
                pymonk_type=LimbAttribute.BEND_ANIMS,
                level_of_detail=2,
                rotate_order=rotate_order,
                matrix=matrix)
        self._add_spread_attr(fingers_anim, fingers_null)
        self._add_cup_attr(fingers_anim, fingers_null)

        self.fingers_anim = fingers_anim
        return self.fingers_anim
    # endregion
