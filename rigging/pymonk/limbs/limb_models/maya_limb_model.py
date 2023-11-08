import pymel.core as pm
import smks_core.utils.maya.attributes.add

from pymel.internal.factories import virtualClasses

from smks_core.logging import SPACE, Indent
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model import \
    AttributeModel
from smks_core.rigging.rigging_node_types import RiggingNodeTypes
from smks_core.utils.maya.attributes import add_attr
from smks_core.exceptions import AttributeNameError
from smks_core.utils.maya.joints import get_joint_type_index
from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention

from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.pymel_limb_exceptions \
    import FollowerError, BaseGuideError, UpGuideError, TipGuideError, \
    PymelLimbMultiAttributeError, MissingPymelLimbAttributeError, \
    BaseGuideJointError, NoGuidesJointsError, MissingRootError
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    abstract_pymel_limb import AbstractPymelLimb

from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as Ae
from smks_core.utils.maya.sides import SupaSides


class MayaLimbModel(AbstractPymelLimb):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limbs.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLimb specific
    _jointClassID = 'pymel_limb'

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
            new_attr = add_attr(new_node, attribute_type, attr_name,
                                min_value=min_value, max_value=max_value,
                                keyable=keyable)

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @property
    def root(self):
        """
        DEPRECATED
        Recursively return the root element of the chain (Bottom-up method)
        :return: root PymelLimb
        :rtype: MayaLimbModel
        """
        LOGGER.warning('DEPRECATED: Please use Limb.root method instead')
        parent = self.getParent()
        if isinstance(parent, MayaLimbModel):
            return parent.root
        else:
            if self.otherType.get() == PymonkEnum.ROOT:
                return self
            else:
                raise MissingRootError(f'{self} seem to be the top limb but '
                                       f'is not of type {PymonkEnum.ROOT}.')

    @property
    def naming_convention(self):
        # LOGGER.warning('DEPRECATED: Please use Limb.naming_convention property '
        #                'instead')
        return get_convention(self.naming_convention_name.get())

    @property
    def label(self):
        """
        DEPRECATED
        :return:
        :rtype:
        """
        # LOGGER.warning('DEPRECATED: Please use Limb.label method instead')
        # raise DeprecationWarning('DEPRECATED: Please use Limb.label method instead')
        core_name = self.otherType.get()
        increment = str(self.increment.get()) if self.increment.get() else ''

        return f'{core_name}{increment}'

    @property
    def is_root(self):
        if self.otherType.get() != PymonkEnum.ROOT:
            return False
        return True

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

    # def get_root_attribute(self, attribute_name):
    #     """
    #     :param attribute_name: attribute name
    #     :type attribute_name: str
    #     :return: a Pymel Attribute of self.root
    #     :rtype: pm.Attribute
    #     """
    #     return self.get_any_attribute(self.root, attribute_name)

    # def get_attribute_value(self, attribute_name):
    #     try:
    #         attribute = self.get_attribute(attribute_name)
    #         return attribute.get()
    #     except MissingPymelLimbAttributeError as e:
    #         LOGGER.warning(str(e))
    #         return None

    def get_tip_joint(self):
        LOGGER.warning('DEPRECATED: Please use Limb.tip_joint property instead')
        return self.get_connected_element(Ae.TIP_JOINT)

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
    def add_attr(self, *args, **kwargs):
        """
        Add a new attribute to self (PymelLimb).
        :param args: packed arguments
        :type args: list, tuple
        :param kwargs: keyword arguments
        :type kwargs: dict
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        LOGGER.warning('DEPRECATED please use Limb.add_limb_attribute method '
                       'instead')
        new_args = list(args)
        new_args.insert(0, self)
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'new_args: {new_args}')
        try:
            return add_attr(*new_args, **kwargs)
        except AttributeNameError as e:
            raise e

    @unlock
    def add_limb_attribute(self, attribute_model, dv=None):
        """
        Add a new attribute to self (PymelLimb) and set its default value.
        WARNING: Duplicate of MayaLimbAttributesManager.add_limb_attribute
        method.
        :param attribute_model:
        :type attribute_model: AttributeModel
        :param dv: default value
        :type dv: Any
        :return: newly created Pymel attribute.
        :rtype: pm.Attribute
        """
        assert (isinstance(attribute_model, AttributeModel)), \
            f'Expected an AttributeModel, got: {attribute_model} (type: ' \
            f'{type(attribute_model)})'
        attr_type = attribute_model.attribute_type
        assert attr_type, f'Expected an attr_type, got: {attr_type}.'
        kwargs = attribute_model.get_kwargs()
        if dv:
            kwargs['dv'] = dv
        return add_attr(self, attr_type, str(attribute_model), **kwargs)

    def add_enum_attr(self, attr_name):
        """
        Factorize attribute creation bu delegating type and kwargs to a single
        source.
        WIP
        :param attr_name:
        :type attr_name: str
        """
        attr_type = Ae.get_attr_type(attr_name)
        kwargs = Ae.get_attr_kwargs(attr_name)
        smks_core.utils.maya.attributes.add.add_attr(attr_type, attr_name, **kwargs)


    @unlock
    def connect_attr(self, source_attr, destination_attr, lock_source=False,
                     lock_destination=False, force=False):
        """
        Unlock PymelLimb and connect given source_attr to given destination
        attr.
        :param source_attr:
        :type source_attr: pm.Attribute
        :param destination_attr:
        :type destination_attr: pm.Attribute
        :param lock_source:
        :type lock_source: bool
        :param lock_destination:
        :type lock_destination: bool
        :param force:
        :type force: bool
        :return:
        :rtype:
        """
        LOGGER.warning('DEPRECATED - Please use Limb.connect_attr method '
                       'instead.')
        LOGGER.debug(f'Connecting {source_attr} -> {destination_attr} 1...')
        LOGGER.debug(f'lock_source: {lock_source}')
        LOGGER.debug(f'lock_destination: {lock_destination}')
        # if not source_attr:
        #     raise ValueError(f'Expected a source attribute, got:'
        #                      f' {source_attr}.')
        # if not destination_attr:
        #     raise ValueError(f'Expected a destination attribute, got: '
        #                      f'{destination_attr}.')
        if source_attr == destination_attr:
            raise ValueError(f'Expected different attributes for source and '
                             f'destination, got: {source_attr},'
                             f' {destination_attr}.')

        try:
            source_attr = pm.PyNode(source_attr)
        except pm.MayaNodeError:
            source_attr = self.get_attribute(source_attr)

        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.get_attribute(destination_attr)

        attrs = (source_attr, destination_attr)
        lock_nodes = []
        lock_attrs = []
        for attr in attrs:
            node = attr.node()
            lock_node = pm.lockNode(node, q=True, lock=True)[0]
            lock_nodes.append(lock_node)
            if lock_node:
                pm.lockNode(node, lock=False)

            lock_attr = attr.get(lock=True)
            lock_attrs.append(lock_attr)
            if lock_attr:
                attr.set(lock=False)

        LOGGER.debug(f'Connecting {source_attr} -> {destination_attr} 2...')
        pm.connectAttr(source_attr, destination_attr, lock=False, force=force)

        for attr, lock_node, lock_attr in zip(attrs, lock_nodes, lock_attrs):
            node = attr.node()
            if lock_node:
                pm.lockNode(node, lock=True)
            if lock_attr:
                attr.set(lock=True)

    # @unlock
    # def setParent(self, *args, **kwargs):
    #     # LOGGER.warning('DEPRECATED - Use Limb.set_parent method instead.')
    #     raise DeprecationWarning('DEPRECATED - Use Limb.set_parent method instead.')
    #     super().setParent(*args, **kwargs)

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

    # @unlock
    # def set_background_path(self, background_path):
    #     if not isinstance(background_path, str):
    #         raise TypeError(f'Expected an asset_name of type {str}, got '
    #                         f'{type(background_path)}')
    #
    #     if not self.is_root:
    #         raise TypeError(f'Expected a \'{PymonkEnum.ROOT}\', got '
    #                         f'{self.otherType.get()}. Background Path name can '
    #                         f'only be set on PymelLimbs of type '
    #                         f'\'{PymonkEnum.ROOT}\'.')
    #
    #     LOGGER.info(f'Adding {Ae.BACKGROUND_PATH} string attribute to self'
    #                 f' {self}...')
    #     self.add_attr('string', Ae.BACKGROUND_PATH)
    #     background_path_attr = self.get_attribute(Ae.BACKGROUND_PATH)
    #     background_path_attr.set(background_path)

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

    def get_connected_elements(self, attribute_name):
        """
        :param attribute_name: attribute name to search connections from
        :type attribute_name: str
        :return: all connections from given attribute or None
        :rtype: list
        :raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        LOGGER.warning('DEPRECATED: Please use Limb.get_connected_elements '
                       'method instead.')
        LOGGER.debug(f'Getting connected_elements from {self}.{attribute_name}')
        try:
            attribute = self.get_attribute(attribute_name)
            LOGGER.debug(f'attribute: {attribute}')
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            LOGGER.debug(f'connections: {connections}')
            return connections
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))

    def get_connected_element(self, attribute_name):
        """
        :param attribute_name: attribute name to search a connection from
        :type attribute_name: str
        :return: first and unique connection found from given attribute
        :rtype: Pymel Maya Node
        :raises:
            PymelLimbMultiAttributeError: if given attribute has more than one
            node connected
        """
        LOGGER.warning('DEPRECATED: Please use Limb.get_connected_element '
                       'method instead.')
        LOGGER.debug(f'Getting connected_element from {self}.{attribute_name}')
        connections = self.get_connected_elements(attribute_name)
        LOGGER.debug(f'connections: {connections}')
        if not connections:
            LOGGER.debug(f'No connection found from attribute named: '
                           f'\'{attribute_name}\'.')
            LOGGER.debug('Returning None.')
            return None
        if len(connections) > 1:
            raise PymelLimbMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        LOGGER.debug(f'Returning connections[0]: {connections[0]}')
        return connections[0]

    def get_guides_grp(self):
        """
        root only
        :return: list of maya nodes connected to the guides_grp attribute
        :rtype: list
        """
        LOGGER.warning('DEPRECATED: Please use Limb.guides_grp property '
                       'instead.')
        return self.root.get_connected_element(Ae.GUIDES_GRP)

    # def get_guide_joints_grp(self):
    #     """
    #     root only
    #     :return: single maya node connected to the guides_grp attribute
    #     :rtype: Pymel Maya Node
    #     """
    #     LOGGER.warning('DEPRECATED: Please use Limb.guide_joints_grp property '
    #                    'instead.')
    #     return self.root.get_connected_element(Ae.GUIDE_JOINTS_GRP)

    # def get_guide_helpers_grp(self):
    #     """
    #     root only
    #     :return: single maya node connected to the guides_grp attribute
    #     :rtype: Pymel Maya Node
    #     """
    #     LOGGER.warning('DEPRECATED: Please use Limb.guide_joints_grp property '
    #                    'instead.')
    #     return self.root.get_connected_element(Ae.GUIDE_HELPERS_GRP)

    def get_guides(self):
        LOGGER.warning('DEPRECATED: Please use Limb.guides property instead.')
        return self.get_connected_elements(Ae.GUIDES)

    def get_guides_for_placement(self):
        """
        Return guides in a specific order for placement accuracy (base needs
        to be placed first, then tip, then up, so that split guide can
        finally be placed on the proper plane).
        :return: list containing base_guide, tip_guide, up_guide and
        split_guides if any.
        :rtype: list
        """
        LOGGER.warning('DEPRECATED: Please use Limb.guides property instead.')
        return [self.get_base_guide(), self.get_tip_guide(),
                self.get_up_guide()] + self.get_split_guides()

    def get_guide_joints(self):
        return self.get_connected_elements(Ae.GUIDE_JOINTS)

    def get_followers(self):
        return self.get_connected_elements(Ae.FOLLOWERS)

    def is_follower(self, potential_follower):
        LOGGER.warning('DEPRECATED, use MayaLimb.is_follower.')
        try:
            if potential_follower in self.get_followers():
                LOGGER.debug(f'Limb {potential_follower} is a '
                             f'follower of pymel_limbs {self}.')
                return True
            return False
        except PymelLimbMultiAttributeError as e:
            LOGGER.debug(str(e))
            return False

    def get_edge_color(self, parent_pymel_limb):
        LOGGER.warning('DEPRECATED, use MayaLimb.edge_color.')
        edge_color = PymonkEnum.GREY
        if self.is_follower(parent_pymel_limb):
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color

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

    def get_controllers_mirror(self):
        return self.get_connected_elements(Ae.CONTROLLERS_MIRROR)

    def get_skin_joints(self):
        return self.get_connected_elements(Ae.SKIN_JOINTS)

    def get_skin_joints_mirror(self):
        return self.get_connected_elements(Ae.SKIN_JOINTS_MIRROR)

    def get_fk_joints(self):
        return self.get_connected_elements(Ae.FK_JOINTS)

    def get_fk_anims(self):
        return self.get_connected_elements(Ae.FK_ANIMS)

    def get_fk_controllers_mirror(self):
        return self.get_connected_elements(Ae.CONTROLLERS_MIRROR_FK)

    def get_ik_joints_mirror(self):
        return self.get_connected_elements(Ae.IK_JOINTS_MIRROR)

    def get_ik_joints(self):
        return self.get_connected_elements(Ae.IK_JOINTS)

    def get_ik_anims(self):
        return self.get_connected_elements(Ae.IK_ANIMS)

    def get_ik_root_null(self):
        elements = self.get_connected_elements(Ae.IK_ROOT_NULL)
        amount = len(elements)
        if amount > 1:
            raise IndexError(f'Expected a single ik_root_null, got {amount}')
        return elements[0]

    def get_ik_offset_null(self):
        elements = self.get_connected_elements(Ae.IK_OFFSET_NULL)
        amount = len(elements)
        if amount > 1:
            raise IndexError(f'Expected a single ik_offset_null, got {amount}')
        return elements[0]

    def get_ik_handles(self):
        return self.get_connected_elements(Ae.IK_HANDLES)

    def get_ik_handle_null(self):
        return self.get_connected_elements(Ae.IK_HANDLE_NULL)

    def get_ik_controllers_mirror(self):
        return self.get_connected_elements(Ae.CONTROLLERS_MIRROR_IK)

    def get_system_nodes_mirror(self):
        return self.get_connected_elements(Ae.SYSTEM_NODES_MIRROR)

    def get_ik_snap(self):
        return self.get_connected_elements(Ae.IK_SNAP)

    def get_ik_snap_mirror(self):
        return self.get_connected_elements(Ae.IK_SNAP_MIRROR)

    def get_ik(self):
        return self.get_connected_elements(Ae.IK)

    def get_fk(self):
        return self.get_connected_elements(Ae.FK)

    def get_fk_mirror(self):
        return self.get_connected_elements(Ae.FK_MIRROR)

    def get_ik_mirror(self):
        return self.get_connected_elements(Ae.IK_MIRROR)

    def get_best_fk_anim_parent(self):
        """
        :return: children_plug null if any, or the last fk controller.
        :rtype: pm.nt.Transform
        """
        try:
            return self.get_connected_element(Ae.CHILDREN_ANIMS_ANCHOR)
        except PymelLimbMultiAttributeError:
            return self.get_fk_anims()[-1]

    def get_best_ik_anim_parent(self):
        """
        :return: children_plug null if any, or the last ik controller.
        :rtype: pm.nt.Transform
        """
        return self.get_ik_anims()[-1]

    def get_multi_attributes(self):
        """
        :return: list of all user defined multi attributes.
        :rtype: list
        """
        multi_attributes = []
        for attr in pm.listAttr(self, ud=True):
            LOGGER.debug(attr)
            attribute = pm.Attribute(f'{self}.{attr}')
            attr_type = pm.getAttr(attribute, type=True)
            LOGGER.debug(f'{SPACE}{attribute}: type: {attr_type}')
            if attr_type == 'TdataCompound':
                multi_attributes.append(attr)
        return multi_attributes

    def reset_multi_attributes(self):
        for attr in self.get_multi_attributes():
            self.reset_multi_attr(attr)

    def _unparent_connected_child_pymel_limbs(self, connected_elements):
            connected_node = connected_elements[-1]
            children = pm.listRelatives(connected_node)
            for child in children:
                if pm.hasAttr(child, Ae.LIMB_PART_TYPE):
                    connections = pm.listConnections(
                        f'{child}.{Ae.LIMB_PART_TYPE}', s=True)
                    if connections:
                        child_limb = connections[0]
                        if child_limb != self:
                            pm.parent(child, w=True)

    def delete_attr(self, attr):
        """
        delete given attribute
        :param attr: attribute name
        :type attr: str
        """
        attribute = pm.Attribute(f'{self}.{attr}')
        system_grp = self.root.get_connected_element(Ae.SYSTEM_GRP)
        if pm.objExists(attribute):
            connected_elements = self.get_connected_elements(attr)
            if connected_elements:
                self._unparent_connected_child_pymel_limbs(connected_elements)

            indices = pm.getAttr(attribute, mi=True)
            if indices:
                for i, index in enumerate(indices):
                    connections = pm.listConnections(attribute[i])
                    if connections:
                        connected_nodes = pm.listConnections(connections)
                        if isinstance(connected_nodes, (list, tuple)):
                            if system_grp in connected_nodes:
                                connected_nodes.pop(connected_nodes.index(
                                    system_grp))
                                pm.delete(connected_nodes)
                            elif connected_nodes == system_grp:
                                continue
            self.deleteAttr(attr)

    @unlock
    def reset_multi_attr(self, attribute_name):
        """
        reset an attribute from a limbs loc. Deletes all the connections and
        reset the list
        :param attribute_name: name of the attribute to reset
        :type attribute_name: str
        """

        attribute = self.get_attribute(attribute_name)
        if not pm.addAttr(attribute, q=True, multi=True):
            raise PymelLimbMultiAttributeError(f'Cannot reset non-multi '
                                               f'attribute {attribute}.')
        LOGGER.debug(f'Deleting {self.name()}.{attribute_name}...')
        self.delete_attr(attribute_name)
        self.add_attr('multi', attribute_name)

    @unlock
    def delete_simple_attr(self, node_type):
        """
        reset an attribute from a limbs loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        attribute_name = node_type
        LOGGER.debug(f'Deleting {self.name()}.{attribute_name}...')
        self.delete_attr(attribute_name)

    def delete_limb_elements(self, attribute_name):
        """
        Delete limbs elements connected to an attribute with given attribute_name
        :param attribute_name: name of the attribute to delete connections from
        :type attribute_name: str
        :raises:
            PymelLimbMultiAttributeError: if the attribute is not multi.
        """
        attribute = self.get_attribute(attribute_name)
        is_multi = pm.addAttr(attribute, q=True, multi=True)
        if attribute_name in Ae.DELETABLE_ATTRIBUTES:
            self.delete_simple_attr(attribute_name)
        if not is_multi:
            raise PymelLimbMultiAttributeError(f'Only attributes of type multi '
                                               f'should be deleted. {attribute}'
                                               f' should be skipped.')
        elements = self.get_connected_elements(attribute_name)
        elements_amount = len(elements)
        pm.delete(elements)
        self.reset_multi_attr(attribute_name)

        return elements_amount

    def add_attribute(self, attribute_name, multi=True):
        """
        Add a new multi attribute for element connection to PymelLimb
        :return: pymel instance of an attribute
        :rtype: pm.Attribute
        """
        LOGGER.warning('DEPRECATED, please use Limb.add_attribute method '
                       'instead.')
        if multi:
            self.add_attr('multi', ln=attribute_name, keyable=False)
        else:
            self.add_attr('bool', ln=attribute_name, keyable=False)
        return self.get_attribute(attribute_name)

    def _get_source_attribute_for_connection(self, attribute_name, multi):
        LOGGER.warning('DEPRECATED, please use '
                       'Limb._get_source_attribute_for_connection method'
                       ' instead.')
        ind = Indent(0)
        index = None
        try:
            pymel_attr = self.get_attribute(attribute_name)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Trying to get index from '
                             f'attribute_name...')
                LOGGER.debug(f'pymel_attr.get(): {pymel_attr.get()}')
                index = len(pymel_attr.get())
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))

            pymel_attr = self.add_attribute(attribute_name, multi=multi)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Setting index to default 0.')
                index = 0
        LOGGER.debug(f'{ind.nt(2)}index: {index}')
        return pymel_attr, index

    @staticmethod
    def _get_element_plug_attribute(element, element_plug_attribute_name):
        """
        Add an attribute
        :param element:
        :type element:
        :param element_plug_attribute_name:
        :type element_plug_attribute_name:
        :return:
        :rtype: pm.Attribute
        """
        LOGGER.warning('DEPRECATED, please use '
                       'Limb._get_element_plug_attribute method instead.')
        if isinstance(element, MayaLimbModel):
            element_plug_attribute = element.add_attr(
                'bool', element_plug_attribute_name, **{'keyable': False})
        else:
            LOGGER.debug(f'Adding element_plug_attribute to element '
                         f'{element}...')
            LOGGER.debug(f'element: {element}')
            element_locked = pm.lockNode(element, q=True, lock=True)
            LOGGER.debug(f'pm.lockNode(element, q=True, lock=True): '
                         f'{element_locked}')
            if True in element_locked:
                pm.lockNode(element, lock=False)
            element_plug_attribute = add_attr(
                element, attr_type='bool',
                ln=element_plug_attribute_name, keyable=False)
            if True in element_locked:
                pm.lockNode(element, lock=True)
        return element_plug_attribute

    def _connect_element(self, element, attribute_name,
                         element_plug_attribute_name=Ae.LIMB_PART_TYPE,
                         multi=False):
        """
        Connect:
        self.pymel_limbs.attribute_name > element.element_plug_attribute_name.
        :param element:
        :type element:
        :param attribute_name:
        :type attribute_name:
        :param element_plug_attribute_name:
        :type element_plug_attribute_name:
        :param multi:
        :type multi:
        :raises
            IndexError: if multi is True, but index is None.
            PymelLimbMultiAttributeError: if pymel_attr multi state is different
            from given multi argument.
        """
        if not element:
            raise ValueError(f'Expected a Maya node element, got {element}')
        if not attribute_name:
            raise ValueError(f'Expected an attribute_name, got '
                             f'{attribute_name}')
        if not isinstance(attribute_name, str):
            raise ValueError(f'Expected an attribute_name of type '
                             f'{type(attribute_name)}, got {str}')
        ind = Indent(0)
        LOGGER.debug('Connecting element...')
        LOGGER.debug(f'{ind.nt(1)}element: {element}')
        LOGGER.debug(f'{ind.nt(1)}attribute_name: {attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}element_plug_attribute_name: '
                     f'{element_plug_attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}multi: {multi}')

        # source attribute (PymelLimb)
        pymel_attr, index = self._get_source_attribute_for_connection(
            attribute_name, multi)

        # destination attribute (element)
        args = (element, element_plug_attribute_name)
        try:
            existing_connections = self.get_connected_elements(attribute_name)
            LOGGER.debug(f'element: {element}')
            LOGGER.debug(f'existing_connections: {existing_connections}')
            if element in existing_connections:
                message = (f'element {element} is already connected to '
                           f'{pymel_attr}. Skipping connection.')
                raise ConnectionError(message)
            element_plug_attribute = self.get_any_attribute(*args)
        except (MissingPymelLimbAttributeError, pm.MayaAttributeError):
            element_plug_attribute = self._get_element_plug_attribute(*args)

        is_multi = pm.addAttr(pymel_attr, q=True, multi=True)
        if is_multi != multi:
            non = 'non-' * is_multi
            raise PymelLimbMultiAttributeError(
                f'Cannot connect {pymel_attr} > {element_plug_attribute}.\n'
                f'({pymel_attr} is {non}multi).')
        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            self.connect_attr(pymel_attr[index], element_plug_attribute,
                              lock_destination=True)
        else:
            self.connect_attr(pymel_attr, element_plug_attribute)

    def connect_multi_element(self, element, attribute_name,
                              element_plug_attribute_name=Ae.LIMB_PART_TYPE):
        LOGGER.warning('DEPRECATED, please use Limb.connect_multi_element '
                       'method instead.')
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=True)

    def connect_single_element(
            self, element, attribute_name,
            element_plug_attribute_name=Ae.LIMB_PART_LABEL):
        LOGGER.warning('DEPRECATED, please use Limb.connect_single_element '
                       'method instead.')
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=False)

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
        LOGGER.debug(f'setting {len(attributes_dict)} attributes from dict...')
        for attribute_name, value in attributes_dict.items():
            LOGGER.debug(f'{attribute_name}: {value}')
            self.set_locked_attribute(attribute_name, value)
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
