import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.utils.maya.node_types import NodeTypes

from smks_core.maya.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.typed_attributes \
    import DoubleAttr


class MetacarpalFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._DELETE_ATTRIBUTES.update({Ae.CONNECTED_NULLS, Ae.SPREAD_FACTOR,
                                        Ae.CURL_LIMIT})
        self.curl_limit_attr = None
        self.spread_factor_attr = None
        self.cup_factor_attr = None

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

    # @property
    # def curl_limit_attr(self):
    #     try:
    #         return self.get_attribute(Ae.CURL_LIMIT)
    #     except MissingPymelLimbAttributeError:
    #         return None

    # @property
    # def spread_factor_attr(self):
    #     try:
    #         return self.get_attribute(Ae.SPREAD_FACTOR)
    #     except MissingPymelLimbAttributeError:
    #         return None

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
            kwargs = {
                'matrix': pm.xform(guide_jnt, q=True, ws=True,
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
        connected_nulls = self.connected_nulls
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
        spread_attr = pm.Attribute(f'{fingers_anim_null}.{Ae.SPREAD}')

        # Multiply Spread by spread factor (little finger has a -1 factor)
        spread_mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                       extra_part=Ae.SPREAD)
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
        connected_nulls = self.connected_nulls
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
        cup_attr = pm.Attribute(f'{fingers_anim_null}.{Ae.CUP}')

        # Multiply Spread by spread factor (little finger has a -1 factor)
        cup_mdl = self._create_node(NodeTypes.MULT_DOUBLE_LINEAR,
                                    extra_part=Ae.CUP)
        pm.connectAttr(cup_attr, cup_mdl.input1)
        pm.connectAttr(self.cup_factor_attr, cup_mdl.input2)
        pm.connectAttr(cup_mdl.output, first_null.rotateAxisX, f=True)

    def _add_spread_factor_attr(self, to_model=False):
        """
        Add double spread factor attribute
        :return (pm.nt.Attribute): new spread_factor attribute
        """
        model_attribute = Ae.SPREAD_FACTOR
        limb_settings = self.get_limb_settings(self.type)
        model_attribute.dv = limb_settings.spread_factor
        if to_model:
            # add to the LimbModel
            return self.add_attribute(model_attribute)
        else:
            # add to the fk null
            return self._add_model_attribute(self.connected_nulls[0],
                                             model_attribute)

    def _add_cup_factor_attr(self, to_model=False):
        """
                Add double spread factor attribute
                :return (pm.nt.Attribute): new spread_factor attribute
                """
        model_attribute = Ae.CUP_FACTOR
        limb_settings = self.get_limb_settings(self.type)
        default_cup_factor = limb_settings.cup_factor
        # if default_cup_factor is None:
        #     LOGGER.info(f'default_cup_factor is :{default_cup_factor}. '
        #                 f'Ignoring cup functionality for {self}.')
        #     return None
        model_attribute.dv = default_cup_factor
        if to_model:
            # add to the LimbModel
            return self.add_attribute(model_attribute)
        else:
            # add to the fk null
            return self._add_model_attribute(self.connected_nulls[0],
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
    #     model_attribute = Ae.CURL_LIMIT
    #     limb_settings = self.get_limb_settings(self.type)
    #     model_attribute.dv = limb_settings.curl_limit
    #     if to_model:
    #         # add to the LimbModel
    #         return self.add_attribute(model_attribute)
    #     else:
    #         # add to the fk null
    #         return self._add_model_attribute(self.connected_nulls[0],
    #                                          model_attribute)

    def _get_normalized_curl_attr(
            self, i, curl_attr, curl_min_attr, curl_max_attr):
        # Remap Value
        rv = self._create_node(NodeTypes.REMAP_VALUE,
                               extra_part=f'{i}_{Ae.CURL}')
        pm.connectAttr(curl_attr, rv.inputValue)
        rv.inputMin.set(Ae.CURL.min_value)
        rv.inputMax.set(Ae.CURL.max_value)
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
        model_attribute = DoubleAttr(f'{self.label}_{Ae.CURL}',
                                     min_value=Ae.CURL.min_value,
                                     max_value=Ae.CURL.max_value,
                                     keyable=True)
        curl_attr = self._add_model_attribute(fingers_anim, model_attribute)
        for i, connected_null in enumerate(self.connected_nulls):
            limb_settings = self.get_limb_settings(self.type)

            model_attribute = Ae.CURL_MIN
            model_attribute.dv = limb_settings.curl_min
            curl_min_attr = self._add_model_attribute(connected_null,
                                                      model_attribute)

            model_attribute = Ae.CURL_MAX
            model_attribute.dv = limb_settings.curl_max
            curl_max_attr = self._add_model_attribute(connected_null,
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
        self._disconnect_inverse_scales(self.skin_joints)
        if self.ik_joints:
            raise NotImplementedError('Please disconnect inverse scales on '
                                      'both fk and ik scales.')

        fingers_anim = self.get_fingers_anim(recursive=True)
        if fingers_anim:
            LOGGER.info(f'Connecting finger anims: {fingers_anim}...')
            self._connect_spread(fingers_anim)
            # self._connect_curl(fingers_anim)  # disabled for metacarpals
            self._connect_cup(fingers_anim)
