import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.bounding_boxes import get_dimensions_from_transforms
from smks_core.maya.nodes.enums import MayaNodeType

from smks_core.maya.nodes.shapes.presets.enums import ShapePreset
from smks_core.pymonk.limbs.limb import Limb

from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.pymonk.maya.attribute_registry import AttributeRegistry
from smks_core.pymonk.maya.maya_limb_models.limb_model_properties import (
    item_limb_property)
from smks_core.maya.nodes.tools import add_model_attribute


class HandFingersRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, limb: Limb):
        super().__init__(limb)
        self._DELETE_ATTRIBUTES.add(AttributeRegistry.BEND_ANIMS)

    fingers_anim = item_limb_property(AttributeRegistry.FINGERS_ANIM)

    @property
    def children_models(self):
        # return [child.model for child in self.limb.children]
        return self.limb.children_maya_limb_models

    def _add_spread_attr(self, fingers_anim, fingers_null):
        spread_anim_attr = add_model_attribute(fingers_anim,
                                               AttributeRegistry.SPREAD)

        spread_attr = add_model_attribute(fingers_null,
                                          AttributeRegistry.SPREAD)
        spread_min_attr = add_model_attribute(fingers_null,
                                              AttributeRegistry.SPREAD_MIN)
        spread_max_attr = add_model_attribute(fingers_null,
                                              AttributeRegistry.SPREAD_MAX)

        # Remap Value
        rv = self._create_node(MayaNodeType.REMAP_VALUE,
                               extra_part=f'{AttributeRegistry.SPREAD}_remap')
        pm.connectAttr(spread_anim_attr, rv.inputValue)
        rv.inputMin.set(AttributeRegistry.SPREAD.min_value)
        rv.inputMax.set(AttributeRegistry.SPREAD.max_value)
        pm.connectAttr(spread_min_attr, rv.outputMin)
        pm.connectAttr(spread_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, spread_attr)

    def _add_cup_attr(self, fingers_anim, fingers_null):
        cup_anim_attr = add_model_attribute(fingers_anim,
                                            AttributeRegistry.CUP)

        cup_attr = add_model_attribute(fingers_null, AttributeRegistry.CUP)
        cup_min_attr = add_model_attribute(fingers_null,
                                           AttributeRegistry.CUP_MIN)
        cup_max_attr = add_model_attribute(fingers_null,
                                           AttributeRegistry.CUP_MAX)

        # Remap Value
        rv = self._create_node(MayaNodeType.REMAP_VALUE,
                               extra_part=f'{AttributeRegistry.CUP}_remap')
        pm.connectAttr(cup_anim_attr, rv.inputValue)
        rv.inputMin.set(AttributeRegistry.CUP.min_value)
        rv.inputMax.set(AttributeRegistry.CUP.max_value)
        pm.connectAttr(cup_min_attr, rv.outputMin)
        pm.connectAttr(cup_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, cup_attr)

    def _create_fingers_anim(self):
        limbs = self.limb.get_children(recursive=True)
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

        parent = self.children_anim_anchor
        kwargs = {'matrix': pm.xform(parent, q=True, ws=True, matrix=True)}
        fingers_null = self._create_null('fingers',
                                           parent=parent, **kwargs)
        fingers_anim = self._create_anim(
                name='fingers',
                shape_direction=self.limb.aim_vector,
                shape_preset=ShapePreset.SHIFTEDCUBE,
                scale=scale,
                parent=fingers_null,
                parent_controller=parent_controller,
                pymonk_type=AttributeRegistry.BEND_ANIMS,
                **kwargs)
        # set_color(fingers_anim, self.ik_color)
        self._set_anim_color(fingers_anim, self.limb.ik_color)

        self._add_spread_attr(fingers_anim, fingers_null)
        self._add_cup_attr(fingers_anim, fingers_null)

        self.fingers_anim = fingers_anim
        return self.fingers_anim

    @property
    def finger_children(self):
        """
        Property that checks if the object has children representing fingers or
        metacarpals.

        This property iterates through the children of the object and examines
        their types.
        If any child has a type containing 'finger' or 'metacarpal', the
        property returns True.
        Otherwise, it returns False.

        Returns:
            bool: True if the object has finger or metacarpal children, False
            otherwise.
        """
        for child in self.limb.children:
            child_type = child.build_type
            if 'finger' in child_type or 'metacarpal' in child_type:
                return True
        return False

    def build(self):
        if self.limb.children:
            if self.finger_children:
                self._create_fingers_anim()
                self._create_or_update_limb_anim_set(
                        (AttributeRegistry.BEND_ANIMS, ))
