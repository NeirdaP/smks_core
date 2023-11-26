import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes import \
    (DoubleAttr, )
from smks_core.utils.maya.node_types import NodeTypes


class FingerFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.add(Ae.CONNECTED_NULLS)


    def get_fingers_anim(self, recursive=True):
        fingers_anim = self.fingers_anim
        if fingers_anim:
            return fingers_anim
        if self.parent:
            return self.parent.get_fingers_anim(recursive=recursive)
        return None


    @property
    def fingers_anim(self):
        return self.get_element(Ae.FINGERS_ANIM)

    @property
    def connected_nulls(self):
        return self.get_elements(Ae.CONNECTED_NULLS)

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.fk_anim_grp:
            parent = first_controller_parent

        anims = []
        for i, guide_jnt in enumerate(self.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(name, parent=parent, **kwargs)
            self.connect_multi_element(
                null, Ae.FK_ANIM_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)

            connected_null = self._create_null(f'{name}_connected',
                                               parent=null, **kwargs)
            self.connect_multi_element(
                connected_null, Ae.CONNECTED_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)

            parent_controller = anims[-1] if i else first_controller_parent
            anim = self._create_anim(name, parent=connected_null,
                                     parent_controller=parent_controller,
                                     **kwargs)
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)

            parent = anim
        LOGGER.info(f'anims: {anims}')

    def _connect_finger_anims(self, fingers_anim):
        assert fingers_anim, f'Expected a fingers_anim, got: {fingers_anim}.'
        curl_attr = self._add_model_attribute(
            fingers_anim, DoubleAttr(f'{self.label}_curl', keyable=True))
        connected_nulls = self.connected_nulls
        for connected_null in connected_nulls:
            pm.connectAttr(curl_attr, connected_null.rx)

        # TODO - find a better way to get fingers_anim_null (label attribute?)
        fingers_anim_null = fingers_anim.getParent()
        self._add_model_attribute(fingers_anim_null, Ae.SPREAD_FACTOR)

        spread_factor_attr = self.get_spread_factor_attr
        spread_attr = pm.PyNode(f'{fingers_anim}.{Ae.SPREAD}')
        spread_mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                       extra_part='spread')
        pm.connectAttr(spread_attr, spread_mdl.input1)
        pm.connectAttr(spread_factor_attr, spread_mdl.input2)
        pm.connectAttr(spread_mdl.output, connected_nulls[0].rz)

    def build(self):
        """
        Run Fk Rig builder and then connect the fingers attributes
        :return:
        """
        super().build()
        fingers_anim = self.get_fingers_anim(recursive=True)
        if fingers_anim:
            LOGGER.info(f'Connecting finger anims: {fingers_anim}...')
            self._connect_finger_anims(fingers_anim)
