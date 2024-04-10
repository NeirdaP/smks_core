import pymel.core as pm
from pymel.internal.factories import virtualClasses

from smks_core.logging import LOGGER, Indent

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.joints import get_joint_type_index
from smks_core.maya.naming_conventions.naming_convention import SupaSides

from smks_core.maya.naming_conventions.rigging_node_types import RiggingNodeTypes
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attribute import (
    ModelAttribute)
from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.maya.rigging.pymonk.pymonk_exceptions import (
    FollowerError, BaseGuideError, UpGuideError, TipGuideError,
    PymelLimbMultiAttributeError, MissingPymelLimbAttributeError,
    BaseGuideJointError, NoGuidesJointsError)
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_decorators import unlock
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model._abstract_pymel_limb import _AbstractPymelLimb
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)



class MayaLimbModel(_AbstractPymelLimb):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limbs.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLimb specific
    _jointClassID = 'pymel_limb'

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, new_node, **kwargs):
        """
        Mimics ModelLoc's _postCreateVirtual and add more attributes
        :param new_node: New Virtual Instance node
        :type new_node: MayaLimbModel
        :param kwargs: keyword arguments to be passed on to the Pymel creation
        :type kwargs: dict
        """
        # CustomPymelJoint ID attribute creation
        new_node.addAttr(cls._jointClassID, at='bool', dv=True)
        new_node.setAttr(cls._jointClassID, lock=True)
        for attr_name in Ae.CREATION_ATTRIBUTES:
            attribute_type = attr_name.attribute_type
            min_value = attr_name.min_value
            max_value = attr_name.max_value
            keyable = attr_name.keyable
            if keyable is None:
                raise ValueError(f'Expected an int keyable value for '
                                 f'{attr_name}, got: {keyable}.')
            new_attr = add_attr(new_node, attribute_type, attr_name,
                                min_value=min_value, max_value=max_value,
                                keyable=keyable)

    @property
    def limb_type(self):
        return self.otherType.get()

    @property
    def is_root(self):
        if self.limb_type != PymonkEnum.ROOT:
            return False
        return True

    @property
    def limb_increment(self):
        return self.increment.get()

    @staticmethod
    def get_any_attribute(node, attribute_name):
        """
        :param node: maya node
        :type node:
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: Pymel Attribute
        :rtype: pm.Attribute
        """
        # LOGGER.warning('DEPRECATED: Please use Limb.get_any_attribute method '
        #                'instead')
        return pm.Attribute(f'{node}.{attribute_name}')

    def get_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Pymel Attribute of self
        :rtype: pm.Attribute
        :raises:
            MissingPymelLimbAttributeError: if attribute does not exist
        """
        try:
            return self.get_any_attribute(self, attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise MissingPymelLimbAttributeError(str(e))

    def set_maya_joint_type_label(self, new_type):
        """
        Synchronize maya joint type label built in attribute's value with
        given new limb_type and update otherType attribute if given new_type
        does not exist in the builtin enum list and get_joint_type_index
        function returns index 18.
        :param new_type: Pymonk limbs type (in lower snake case).
        :type new_type: str
        :raises:
            NameError: if the first character of new_type is not lower case.
        """
        if new_type[0].isupper():
            raise NameError(f'Expected lower case new_type, got {new_type}.')
        index = get_joint_type_index(new_type)
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    @unlock
    def add_limb_attribute(self, attribute_model, dv=None):
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        WARNING: Duplicate of MayaLimbAttributesManager.add_limb_attribute
        method.
        :param attribute_model:
        :type attribute_model: ModelAttribute
        :param dv: default value
        :type dv: Any
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        assert (isinstance(attribute_model, ModelAttribute)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        attr_type = attribute_model.attribute_type
        assert attr_type, f'Expected an attr_type, got: {attr_type}.'
        kwargs = attribute_model.get_kwargs()
        if dv:
            kwargs['dv'] = dv
        return add_attr(self, attr_type, str(attribute_model), **kwargs)

    @unlock
    def set_asset_name(self, asset_name):
        if not isinstance(asset_name, str):
            raise TypeError(f'Expected an asset_name of type {str}, got '
                            f'{type(asset_name)}')

        if not self.is_root:
            raise TypeError(f'Expected a \'{PymonkEnum.ROOT}\', got '
                            f'{self.otherType.get()}. Asset name can only be '
                            f'set on PymelLimbs of type \'{PymonkEnum.ROOT}\'.')
        self.add_attr('string', Ae.ASSET_NAME)
        self.asset_name.set(asset_name)

    @unlock
    def set_name(self):
        """
        Compute name based on increment attribute's value and sets self's
        name if any different.
        :return: New name if renamed, else None
        :rtype: str, None
        """
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}setting name of self: {self}...')
        LOGGER.debug(f'{ind.nt(1)}self.label: {self.label}')
        LOGGER.debug(f'{ind.nt(1)}self.increment: {self.increment.get()}')
        new_name = self.naming_convention.get_name(
            core_name=self.label, item_type=RiggingNodeTypes.LIMB,
            side=self.get_side_name(), extra_part='')
        LOGGER.debug(f'{ind.nt(1)}new_name: {new_name}')
        if self.nodeName() != new_name:
            LOGGER.debug(f'{ind.nt(2)}Renaming {self} '
                         f'({self.global_index.get()}) into {new_name}...')
            result = pm.rename(self, new_name)
            LOGGER.debug(f'Result: {result}')
            return result
        return None

    @unlock
    def set_color(self, color):
        self.color.set(lock=False)
        self.color.set(color, lock=True)

    def get_side_name(self):
        """
        Return Enum label associated with current side enum index
        :return: Side Name (Left, Right, Center, None)
        :rtype: str, unicode or None
        """
        enum_dict = self.side.getEnums()
        current_index = self.side.get()
        side_name = enum_dict.get(current_index)
        return side_name.lower() if side_name != 'None' else None

    def get_side_names(self):
        limb_sides = self.limb_sides.get()
        if limb_sides == 1:
            side_names = (self.get_side_name(), )
        elif limb_sides == 3:
            side_names = (SupaSides.EXPLICIT_CENTER, SupaSides.LEFT, SupaSides.RIGHT)
        else:
            raise ValueError(f'Expected either a limb_sides value of 1 or 3, '
                             f'got {limb_sides}.')
        LOGGER.debug(f'Returning side_names: {side_names}')
        return side_names

    def get_limb_sides(self):
        return self.limb_sides.get()

    @property
    def is_sided(self):
        return self.side.get() in (1, 2)

    def get_parent(self):
        parent_relatives = pm.listRelatives(self, type=MayaLimbModel, p=True)
        if not parent_relatives:
            return None
        if len(parent_relatives) > 1:
            raise IndexError(f'Expected only one parent relative for {self}, '
                             f'got {parent_relatives}')
        return parent_relatives[0]

    @unlock
    def set_parent(self, new_parent):
        LOGGER.info(f'Parenting {self} to new_parent {new_parent}...')
        self.setParent(new_parent)

    def get_children(self, ad=False):
        relatives = pm.listRelatives(self, type=MayaLimbModel, allDescendents=ad)
        return relatives

    def get_guide_joints(self):
        return self.get_connected_elements(Ae.GUIDE_JOINTS)

    def get_followers(self):
        return self.get_connected_elements(Ae.FOLLOWERS)

    def get_leader(self):
        """
        :return: leader PymelLimb, if any is connected, or None otherwise.
        :rtype: None, PymelLimb
        :raises
            IndexError: if more than one leader is found.
        """
        try:
            attribute = self.get_attribute(Ae.FOLLOWER_PLUG)
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            return None
        leaders = pm.listConnections(attribute, s=True, d=False)
        if not leaders:
            return None
        if len(leaders) > 1:
            raise IndexError(f'Expected a single leader, got {leaders}')
        return leaders[0]

    def get_base_guide(self):
        try:
            base_guide = self.get_connected_element(Ae.BASE_GUIDE)
            if not base_guide:
                raise BaseGuideError(f'Limb {self} does not have any base '
                                     f'guide.')
            return base_guide
        except MissingPymelLimbAttributeError as e:
            LOGGER.warning(str(e))
            LOGGER.info('Raising BaseGuideError...')
            raise BaseGuideError(str(e))

    def get_up_guide(self):
        """
        Return the up guide if the limbs has any and None if the limbs has only
        1 single guide.
        :return: up guide
        :rtype: pm.nt.Transform, None
        :raises:
            UpGuideError: if no guide has any "up" attribute
        """
        try:
            return self.get_connected_element(Ae.UP_GUIDE)
        except PymelLimbMultiAttributeError as e:
            raise UpGuideError(str(e))

    def get_tip_guide(self):
        """
        Return the tip guide if the limbs has any and None if the limbs has only
        1 single guide.
        :return: tip guide
        :rtype: pm.nt.Transform, None
        :raises:
            TipGuideError: if no guide has any "tip" attribute
        """
        try:
            return self.get_connected_element(Ae.TIP_GUIDE)
        except PymelLimbMultiAttributeError as e:
            raise TipGuideError(str(e))

    def get_split_guides(self):
        base_guide = self.get_base_guide()
        try:
            tip_guide = self.get_tip_guide()
        except TipGuideError as e:
            LOGGER.warning(str(e))
            tip_guide = None
        try:
            up_guide = self.get_up_guide()
        except UpGuideError as e:
            LOGGER.warning(str(e))
            up_guide = None

        return [guide for guide in self.get_guides()
                if guide not in (base_guide, tip_guide, up_guide)]

    def get_base_guide_joint(self):
        return self.get_connected_element(Ae.BASE_GUIDE_JOINT)

    def get_split_guide_joints(self):
        try:
            guide_joints = self.get_guide_joints()
        except PymelLimbMultiAttributeError:
            raise NoGuidesJointsError(f'Limb {self} has no guide joints.')
        try:
            base_guide_joint = self.get_base_guide_joint()
        except PymelLimbMultiAttributeError:
            raise BaseGuideJointError(f'Limb {self} has no base_guide_joint.')
        return [guide_joint for guide_joint in guide_joints
                if guide_joint not in (base_guide_joint, )]

    def get_follower_guides(self):
        return self.get_connected_elements(Ae.FOLLOWER_GUIDES)

    def get_system_nodes(self):
        return self.get_connected_elements(Ae.SYSTEM_NODES)

    def get_guide_system_nodes(self):
        return self.get_connected_elements(Ae.GUIDE_SYSTEM_NODES)

    def get_anims(self):
        controllers = []
        for _ in Ae.ALL_ANIMS:
            try:
                controllers.extend(self.get_connected_elements(_))
            except MissingPymelLimbAttributeError:
                continue
        return controllers



    def get_ik_anims(self):
        return self.get_elements(Ae.IK_ANIMS)

    @property
    def ik_root_null(self):
        return self.get_element(Ae.IK_ROOT_NULL)

    def get_ik_root_null(self):
        elements = self.get_elements(Ae.IK_ROOT_NULL)
        amount = len(elements)
        if amount > 1:
            raise IndexError(f'Expected a single ik_root_null, got {amount}')
        return elements[0]

    @property
    def ik_offset_null(self):
        return self.get_element(Ae.IK_OFFSET_NULL)
        # amount = len(elements)
        # if amount > 1:
        #     raise IndexError(f'Expected a single ik_offset_null, got {amount}')
        # return elements[0]

    @property
    def ik_handles(self):
        return self.get_connected_elements(Ae.IK_HANDLES)

    @property
    def ik_handle_null(self):
        return self.get_element(Ae.IK_HANDLE_NULL)

    def get_ik_handle_null(self):
        return self.get_connected_elements(Ae.IK_HANDLE_NULL)

    @unlock
    def add_follower(self, follower):
        """

        :param follower:
        :type follower:
        :return:
        :rtype:
        :raises
            TypeError: if given follower is not a PymelLimb.
            FollowerError: if self is already a follower or follower, or if
            follower is already a follower of self
        """
        LOGGER.warning('DEPRECATED - Please use '
                       'MayaLimbModelManager.add_follower() method instead.')
        if not isinstance(follower, MayaLimbModel):
            raise TypeError(f'Expected a follower of type {MayaLimbModel}, '
                            f'got {follower} ({type(follower)}).')
        try:
            self.get_attribute(Ae.FOLLOWERS)
        except MissingPymelLimbAttributeError:
            self.add_attr('multi', Ae.FOLLOWERS)
        if self.is_follower(follower):
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        if follower.is_follower(self):
            raise FollowerError(f'Limb {self} is already a follower of '
                                f'{follower}.')
        self.connect_multi_element(follower, Ae.FOLLOWERS,
                                   element_plug_attribute_name=Ae.FOLLOWER_PLUG)

    @unlock
    def set_locked_attribute(self, attribute_name, value):
        """
        Set a PymelLimb locked attribute's value and then re-lock it back.
        :param attribute_name: name of the attribute
        :type attribute_name: str
        :param value: new value of the attribute
        :type value: bool, int
        """
        attribute = self.get_attribute(attribute_name)
        attribute.set(lock=False)
        if attribute_name == Ae.SIDE:
            value = value.capitalize()
        attribute.set(value, lock=True)

    def set_attributes_from_dict(self, attributes_dict):
        for attribute_name, value in attributes_dict.items():
            try:
                self.set_locked_attribute(attribute_name, value)
            except MissingPymelLimbAttributeError as e:
                LOGGER.warning(str(e))
        side = attributes_dict.get('side')
        if side:
            color = PymonkEnum.SIDE_TO_COLOR.get(side)
            self.set_locked_attribute('color', color)
        # self.set_name()

    def get_limb_config(self):
        LOGGER.warning('DEPRECATED - Please use MayaLimbModelManager.config '
                       'property instead.')
        limb_settings_dict = {}
        for attr_name in Ae.LIMB_SETTINGS:
            try:
                value = self.get_attribute(attr_name).get()
                # Filter Vector class returned by Pymel on get float3 attributes
                if isinstance(value, pm.dt.Vector):
                    value = value.get()
                limb_settings_dict[attr_name] = value
            except pm.MayaAttributeError:
                continue
        # override side index (int) by side_name (str)
        limb_settings_dict['side'] = self.get_side_name()
        limb_settings_dict['radius'] = self.radius.get()
        return limb_settings_dict

    def symmetries(self, pymel_limb, mirror_vector=(-1, 1, 1)):
        """
        Set self SYMMETRIC_ATTRIBUTES values the same as given pymel_limbs, but
        negated through the mirror_vector.
        :param pymel_limb:
        :type pymel_limb: MayaLimbModel
        :param mirror_vector: mirror vector to negate coordinates from.
        Default is: (-1, 1, 1).
        :type mirror_vector: tuple, list
        """
        LOGGER.warning('DEPRECATED - Please use '
                       'MayaLimbModelManager.symmetries() method instead.')
        for attr in Ae.SYMMETRIC_ATTRIBUTES:
            source_attr = pymel_limb.get_attribute(attr)
            source_value = source_attr.get()
            destination_value = [a * b for a, b in zip(source_value,
                                                       mirror_vector)]
            self.set_locked_attribute(attr, destination_value)

        for attr in Ae.SIGNED_ATTRIBUTES:
            source_attr = pymel_limb.get_attribute(attr)
            source_value = source_attr.get()
            destination_value = [-1 * a for a in source_value]
            self.set_locked_attribute(attr, destination_value)


virtualClasses.register(MayaLimbModel, nameRequired=False)
