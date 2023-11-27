import pymel.core as pm

from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import \
    (DoubleAttr, )
from smks_core.utils.maya.display import set_color

from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_properties import \
    item_limb_property
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.utils.maya.bounding_boxes import (get_dimensions_from_transforms,
                                                 get_dimensions, )
from smks_core.utils.maya.node_types import NodeTypes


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

    def _create_fingers_anim(self):
        limbs = list(self.children_models)
        limbs.insert(0, self.model)
        fk_dimensions = get_dimensions((self.parent.fk_anims[-1], ))
        dimensions = get_dimensions_from_transforms(limbs)
        final_dimensions = [dimensions[0], fk_dimensions[1], dimensions[2]]

        # TODO - Find a better parent controller (IK/FK, both?)
        parent_controller = self.fk_anims[0]

        parent = self.children_anim_anchor
        kwargs = {'matrix': pm.xform(parent, q=True, ws=True, matrix=True)}
        fingers_null = self._create_null('fingers',
                                           parent=parent, **kwargs)
        fingers_anim = self._create_anim(name='fingers',
                                              shape_direction=self.aim_vector,
                                              shape_preset=ShapePresets.SHIFTEDCUBE,
                                              scale=dimensions,
                                              parent=fingers_null,
                                              parent_controller=parent_controller,
                                              pymonk_type=Ae.BEND_ANIMS,
                                              **kwargs)
        set_color(fingers_anim, self.ik_color)

        spread_anim_attr = self._add_model_attribute(fingers_anim, Ae.SPREAD)
        self._add_model_attribute(fingers_anim, Ae.CUP)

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
