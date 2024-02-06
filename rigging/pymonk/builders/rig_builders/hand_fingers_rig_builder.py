import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.rigging.bounding_boxes import draw_bounding_box

from smks_core.utils.maya.bounding_boxes import (get_dimensions_from_transforms,
                                                 get_transforms_bounding_box,
                                                 get_dimensions_from_b_box, )
from smks_core.utils.maya.display import set_color
from smks_core.utils.maya.node_types import NodeTypes

from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_properties import item_limb_property


class HandFingersRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.add(Ae.BEND_ANIMS)

    fingers_anim = item_limb_property(Ae.FINGERS_ANIM)

    @property
    def children_models(self):
        return [child.model for child in self.children]

    def _add_spread_attr(self, fingers_anim, fingers_null):
        spread_anim_attr = self._add_model_attribute(fingers_anim, Ae.SPREAD)

        spread_attr = self._add_model_attribute(fingers_null, Ae.SPREAD)
        spread_min_attr = self._add_model_attribute(fingers_null, Ae.SPREAD_MIN)
        spread_max_attr = self._add_model_attribute(fingers_null, Ae.SPREAD_MAX)

        # Remap Value
        rv = self._create_node(NodeTypes.REMAP_VALUE,
                               extra_part=f'{Ae.SPREAD}_remap')
        pm.connectAttr(spread_anim_attr, rv.inputValue)
        rv.inputMin.set(Ae.SPREAD.min_value)
        rv.inputMax.set(Ae.SPREAD.max_value)
        pm.connectAttr(spread_min_attr, rv.outputMin)
        pm.connectAttr(spread_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, spread_attr)

    def _add_cup_attr(self, fingers_anim, fingers_null):
        cup_anim_attr = self._add_model_attribute(fingers_anim, Ae.CUP)

        cup_attr = self._add_model_attribute(fingers_null, Ae.CUP)
        cup_min_attr = self._add_model_attribute(fingers_null, Ae.CUP_MIN)
        cup_max_attr = self._add_model_attribute(fingers_null, Ae.CUP_MAX)

        # Remap Value
        rv = self._create_node(NodeTypes.REMAP_VALUE,
                               extra_part=f'{Ae.CUP}_remap')
        pm.connectAttr(cup_anim_attr, rv.inputValue)
        rv.inputMin.set(Ae.CUP.min_value)
        rv.inputMax.set(Ae.CUP.max_value)
        pm.connectAttr(cup_min_attr, rv.outputMin)
        pm.connectAttr(cup_max_attr, rv.outputMax)

        pm.connectAttr(rv.outValue, cup_attr)

    def _create_fingers_anim(self):
        limbs = self.get_children(recursive=True)
        limb_models = [limb.model for limb in limbs]
        limb_models.insert(0, self.model)
        LOGGER.info(f'Getting dimensions from limb_models: {limb_models}...')
        dimensions = get_dimensions_from_transforms(limb_models)
        LOGGER.info(f'dimensions: {dimensions}')
        # b_box = get_transforms_bounding_box(limb_models)
        # draw_bounding_box(b_box)
        scale = (max(dimensions), ) * 3

        # TODO - Find a better parent controller (IK/FK, both?)
        parent_controller = self.fk_anims[0]

        parent = self.children_anim_anchor
        kwargs = {'matrix': pm.xform(parent, q=True, ws=True, matrix=True)}
        fingers_null = self._create_null('fingers',
                                           parent=parent, **kwargs)
        fingers_anim = self._create_anim(name='fingers',
                                         shape_direction=self.aim_vector,
                                         shape_preset=ShapePresets.SHIFTEDCUBE,
                                         scale=scale,
                                         parent=fingers_null,
                                         parent_controller=parent_controller,
                                         pymonk_type=Ae.BEND_ANIMS,
                                         **kwargs)
        # set_color(fingers_anim, self.ik_color)
        self._set_anim_color(fingers_anim, self.ik_color)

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
        for child in self.children:
            child_type = child.type
            if 'finger' in child_type or 'metacarpal' in child_type:
                return True
        return False

    def build(self):
        if self.children:
            if self.finger_children:
                self._create_fingers_anim()
                self._create_or_update_limb_anim_set((Ae.BEND_ANIMS, ))
