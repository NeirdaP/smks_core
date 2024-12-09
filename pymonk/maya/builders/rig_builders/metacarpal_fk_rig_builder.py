from typing import cast

import pymel.core as pm

from smks_core.logging import LOGGER
from smks_core.maya.nodes.attributes.attribute_types import DoubleAttr

from smks_core.maya.nodes.enums import MayaNodeType
from smks_core.maya.nodes.xforms.joints.joints import disconnect_inverse_scales
from smks_core.pymonk.limbs.settings.body_limbs.fingers import Fingers

from smks_core.pymonk.maya.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.pymonk.maya.limb_attributes import LimbAttribute
from smks_core.maya.nodes.tools import add_model_attribute
from smks_core.pymonk.maya.maya_limbs.maya_limb import MayaLimb


class MetacarpalFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.limb.deletable_attributes.update({LimbAttribute.CONNECTED_NULLS,
                                               LimbAttribute.SPREAD_FACTOR,
                                               LimbAttribute.CURL_LIMIT})
        self.curl_limit_attr = None
        self.spread_factor_attr = None
        self.cup_factor_attr = None

    def get_fingers_anim(self, limb: MayaLimb, recursive=True):
        fingers_anim = limb.fingers_anim
        if fingers_anim:
            return fingers_anim

        parent = self.parent
        if parent:
            return self.get_fingers_anim(parent, recursive=recursive)
        return None

    # @property
    # def curl_limit_attr(self):
    #     try:
    #         return self.get_attribute(LimbAttribute.CURL_LIMIT)
    #     except MissingPymelLimbAttributeError:
    #         return None

    # @property
    # def spread_factor_attr(self):
    #     try:
    #         return self.get_attribute(LimbAttribute.SPREAD_FACTOR)
    #     except MissingPymelLimbAttributeError:
    #         return None

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        first_controller_parent = self._get_first_anim_parent()
        parent = None
        if not self.limb.fk_anim_grp:
            parent = first_controller_parent

        anims = []
        for i, guide_jnt in enumerate(self.limb.guide_joints):
            name = str(i + 1)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}
            null = self._create_null(name, parent=parent, **kwargs)
            self.limb.elements.connect.multi(
                    null, LimbAttribute.FK_ANIM_NULLS,
                    plug_name=LimbAttribute.LIMB_PART_LABEL)

            connected_null = self._create_null(f'{name}_connected',
                                               parent=null, **kwargs)
            self.limb.elements.connect.multi(
                    connected_null, LimbAttribute.CONNECTED_NULLS,
                    plug_name=LimbAttribute.LIMB_PART_LABEL)

            parent_controller = anims[-1] if i else first_controller_parent
            anim = self._create_anim(name, parent=connected_null,
                                     parent_controller=parent_controller,
                                     **kwargs)
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)

            parent = anim

    def _connect_spread(self, fingers_anim):
        """
        Add a SPREAD_FACTOR custom attribute to the first fk_anim_null of self.
        Connect this attribute and the SPREAD attribute from fingers_anim
        into a multDoubleLinear node and then connects the output of this
        mult node into the first_null's rotate z attribute.
        :param fingers_anim: hand limb's fingers_anim controller (
        pm.nt.Transform).
        :return: None
        """
        connected_nulls = self.limb.connected_nulls
        # first fk_anim_null of self (pm.nt.Transform)
        first_null = connected_nulls[0]

        # self._init_spread_factor_attr(reset=True)
        self.spread_factor_attr = self._add_spread_factor_attr()
        # spread_factor_attr = self.spread_factor_attr

        fingers_anim_null = fingers_anim.getParent()
        assert isinstance(fingers_anim_null, pm.nt.Transform), (
            f'Expected a null of type transform, got: {fingers_anim_null} of '
            f'type: {type(fingers_anim_null)}.')
        shapes = fingers_anim_null.getShapes()
        assert not shapes, (f'Expected a shapeless null, got: '
                            f'{fingers_anim_null} with shapes: {shapes}.')
        spread_attr = pm.PyNode(f'{fingers_anim_null}.{LimbAttribute.SPREAD}')

        # Multiply Spread by spread factor (little finger has a -1 factor)
        spread_mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                       extra_part=LimbAttribute.SPREAD)
        pm.connectAttr(spread_attr, spread_mdl.input1)
        pm.connectAttr(self.spread_factor_attr, spread_mdl.input2)
        pm.connectAttr(spread_mdl.output, first_null.rz)

    def _connect_cup(self, fingers_anim):
        """
        If the cup_factor is not None on the limb_settings, add a CUP_FACTOR
        custom attribute to the first fk_anim_null of self.
        Connect this attribute and the SPREAD attribute from fingers_anim
        into a multDoubleLinear node and then connects the output of this
        mult node into the first_null's rotate z attribute.
        :param fingers_anim: hand limb's fingers_anim controller (
        pm.nt.Transform).
        :return: None
        """
        connected_nulls = self.limb.connected_nulls
        # first fk_anim_null of self (pm.nt.Transform)
        first_null = connected_nulls[0]

        cup_factor_attr = self._add_cup_factor_attr()
        self.cup_factor_attr = cup_factor_attr
        if self.cup_factor_attr is None:
            LOGGER.info(f'default_cup_factor is :{self.cup_factor_attr}. '
                        f'Ignoring cup functionality for {self}.')
            return None

        fingers_anim_null = fingers_anim.getParent()
        assert isinstance(fingers_anim_null, pm.nt.Transform), (
            f'Expected a null of type transform, got: {fingers_anim_null} of '
            f'type: {type(fingers_anim_null)}.')
        shapes = fingers_anim_null.getShapes()
        assert not shapes, (f'Expected a shapeless null, got: '
                            f'{fingers_anim_null} with shapes: {shapes}.')
        cup_attr = pm.PyNode(f'{fingers_anim_null}.{LimbAttribute.CUP}')

        # Multiply Spread by spread factor (little finger has a -1 factor)
        cup_mdl = self._create_node(MayaNodeType.MULT_DOUBLE_LINEAR,
                                    extra_part=LimbAttribute.CUP)
        pm.connectAttr(cup_attr, cup_mdl.input1)
        pm.connectAttr(self.cup_factor_attr, cup_mdl.input2)
        pm.connectAttr(cup_mdl.output, first_null.rotateAxisX, f=True)

    def _add_spread_factor_attr(self, to_model=False):
        """
        Add double spread factor attribute
        :return (pm.nt.Attribute): new spread_factor attribute
        """
        model_attribute = LimbAttribute.SPREAD_FACTOR
        limb_settings = self.limb.default_settings
        model_attribute.dv = limb_settings.spread_factor
        if to_model:
            # add to the LimbModel
            return self.limb.attribute.add(model_attribute)
        else:
            # add to the fk null
            return add_model_attribute(f'{self.limb.connected_nulls[0]}',
                                       model_attribute)

    def _add_cup_factor_attr(self, to_model=False):
        """
                Add double spread factor attribute
                :return (pm.nt.Attribute): new spread_factor attribute
                """
        model_attribute = LimbAttribute.CUP_FACTOR
        limb_settings = self.limb.default_settings
        default_cup_factor = limb_settings.cup_factor
        # if default_cup_factor is None:
        #     LOGGER.info(f'default_cup_factor is :{default_cup_factor}. '
        #                 f'Ignoring cup functionality for {self}.')
        #     return None
        model_attribute.dv = default_cup_factor
        if to_model:
            # add to the LimbModel
            return self.limb.attribute.add(model_attribute)
        else:
            # add to the fk null
            return add_model_attribute(f'{self.limb.connected_nulls[0]}',
                                             model_attribute)

    # def _init_curl_limit_attr(self, reset=False):
    #     if not self.curl_limit_attr:
    #         self._add_curl_limit_attr()
    #     else:
    #         if reset:
    #             limb_settings = self.get_limb_settings(self.type)
    #             self.curl_limit_attr.set(limb_settings.curl_limit)
    #
    # def _init_spread_factor_attr(self, reset=False):
    #     if not self.spread_factor_attr:
    #         self._add_spread_factor_attr()
    #     else:
    #         if reset:
    #             limb_settings = self.get_limb_settings(self.type)
    #             self.spread_factor_attr.set(limb_settings.spread_factor)

    # def _add_curl_limit_attr(self, to_model=False):
    #     """
    #     Add double spread factor attribute
    #     :return (pm.nt.Attribute): new spread_factor attribute
    #     """
    #     model_attribute = LimbAttribute.CURL_LIMIT
    #     limb_settings = self.get_limb_settings(self.type)
    #     model_attribute.dv = limb_settings.curl_limit
    #     if to_model:
    #         # add to the LimbModel
    #         return self.add_attribute(model_attribute)
    #     else:
    #         # add to the fk null
    #         return add_model_attribute(f'{self.connected_nulls[0]}',
    #                                          model_attribute)

    def _get_normalized_curl_attr(
            self, i, curl_attr, curl_min_attr, curl_max_attr):
        # Remap Value
        rv = self._create_node(MayaNodeType.REMAP_VALUE,
                               extra_part=f'{i}_{LimbAttribute.CURL}')
        pm.connectAttr(curl_attr, rv.inputValue)
        rv.inputMin.set(LimbAttribute.CURL.min_value)
        rv.inputMax.set(LimbAttribute.CURL.max_value)
        pm.connectAttr(curl_min_attr, rv.outputMin)
        pm.connectAttr(curl_max_attr, rv.outputMax)

        return rv.outValue

    def _connect_curl(self, fingers_anim):
        """
        Add a "self.label_curl" attribute to hand limb's fingers_anim
        controller and then connect it to every connected_null of the fk finger.
        :param connected_nulls (list): list of self.fk connected_nulls from self
        :param curl_attr (pm.nt.Attribute):
        :return: None
        """
        model_attribute = DoubleAttr(f'{self.limb.unique_label}'
                                     f'_{LimbAttribute.CURL}',
                                     min_value=LimbAttribute.CURL.min_value,
                                     max_value=LimbAttribute.CURL.max_value,
                                     keyable=True)
        curl_attr = add_model_attribute(f'{fingers_anim}', model_attribute)
        for i, connected_null in enumerate(self.limb.connected_nulls):
            limb_settings = self.limb.default_settings

            model_attribute = LimbAttribute.CURL_MIN
            model_attribute.dv = limb_settings.curl_min
            curl_min_attr = add_model_attribute(f'{connected_null}',
                                                      model_attribute)

            model_attribute = LimbAttribute.CURL_MAX
            model_attribute.dv = limb_settings.curl_max
            curl_max_attr = add_model_attribute(connected_null,
                                                      model_attribute)

            normalized_curl_attr = self._get_normalized_curl_attr(
                i, curl_attr, curl_min_attr, curl_max_attr)
            pm.connectAttr(normalized_curl_attr, connected_null.rx)

    def build(self):
        """
        Run Fk Rig builder and then connect the fingers attributes
        :return:
        """
        super().build()
        disconnect_inverse_scales(self.limb.skin_joints)
        if self.limb.ik_joints:
            raise NotImplementedError('Please disconnect inverse scales on '
                                      'both fk and ik scales.')

        fingers_anim = self.get_fingers_anim(self.limb, recursive=True)
        if fingers_anim:
            self._connect_spread(fingers_anim)
            self._connect_cup(fingers_anim)
