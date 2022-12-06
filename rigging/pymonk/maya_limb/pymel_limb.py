from six import string_types

import pymel.core as pm
from pymel.internal.factories import virtualClasses

from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.joints import get_joint_type_index
from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limb_settings.base_limb.limb_exceptions import \
    AssetNameError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    TipGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    UpGuideError

from .pymel_limb_attributes import AttributesEnum


class PymelLimb(pymel_tools.CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limb.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLim specific
    _jointClassID = 'pymel_limb'
    GRAPH_INFO = (
        AttributesEnum.GLOBAL_INDEX,
        AttributesEnum.INCREMENT,
        AttributesEnum.SEGMENTS,
        AttributesEnum.COLOR,
        AttributesEnum.NAMING_CONVENTION_NAME
    )

    @classmethod
    def _postCreateVirtual(cls, new_node, **kwargs):
        """
        Mimics ModelLoc's _postCreateVirtual and add more attributes
        :param new_node: New Virtual Instance node
        :type new_node: PymelLimb
        :param kwargs: keyword arguments to be passed on to the Pymel creation
        :type kwargs: dict
        """
        # CustomPymelJoint ID attribute creation
        new_node.addAttr(cls._jointClassID, at='bool', dv=True)
        new_node.setAttr(cls._jointClassID, lock=True)

        # Global index to identify and rename pymel_limbs if name clashes

        # short attributes
        for _ in (
                AttributesEnum.GLOBAL_INDEX,
                AttributesEnum.INCREMENT,
                AttributesEnum.SEGMENTS,
                AttributesEnum.IK_FK,
                AttributesEnum.ORIENT_SWITCH
        ):
            if _ == AttributesEnum.SEGMENTS:
                # Set Min Value
                new_node.addAttr(_, attributeType='short',
                                 hasMinValue=True, minValue=1)
            else:
                new_node.addAttr(_, attributeType='short')

        # string attributes
        for _ in (
                AttributesEnum.COLOR,
                AttributesEnum.NAMING_CONVENTION_NAME
        ):
            new_node.addAttr(_, dataType="string")

        # double2 attributes
        for _ in (
                AttributesEnum.GRAPH_POSITION,
                AttributesEnum.GRAPH_OFFSET,
                AttributesEnum.GRAPH_SIZE,
                AttributesEnum.GRAPH_DIRECTION
        ):
            attribute_type = 'double2'
            new_node.addAttr(_, attributeType=attribute_type)
            new_node.addAttr(
                '{}_x'.format(_), attributeType=attribute_type[:-1],
                parent=_)
            new_node.addAttr(
                '{}_y'.format(_), attributeType=attribute_type[:-1],
                parent=_)

        # # double3 attributes
        # for _ in (AttributesEnum.DIRECTION, AttributesEnum.OFFSET):
        #     attribute_type = 'double3'
        #     new_node.addAttr(_, attributeType=attribute_type)
        #     new_node.addAttr(
        #         '{}_x'.format(_), attributeType=attribute_type[:-1],
        #         parent=_)
        #     new_node.addAttr(
        #         '{}_y'.format(_), attributeType=attribute_type[:-1],
        #         parent=_)
        #     new_node.addAttr(
        #         '{}_z'.format(_), attributeType=attribute_type[:-1],
        #         parent=_)
        #
        # # float attributes
        # new_node.addAttr(AttributesEnum.LENGTH, attributeType='double',
        #                  hasMinValue=True, minValue=0)

        for _ in (
                AttributesEnum.GUIDES,
                AttributesEnum.GUIDE_SYSTEM_NODES,
                AttributesEnum.CONTROLLERS,
                AttributesEnum.SKIN_JOINTS,
                AttributesEnum.SYSTEM_NODES
        ):
            new_node.addAttr(_, multi=True)

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @property
    def root(self):
        """
        Recursively return the root element of the chain (Bottom-up method)
        :return: root PymelLimb
        :rtype: PymelLimb
        """
        parent = self.getParent()
        if isinstance(parent, PymelLimb):
            # LOGGER.info('parent {} is a LimbLoc...'.format(parent))
            return parent.root
        elif not isinstance(parent, PymelLimb):
            LOGGER.info('parent {} is not a PymelLimb.'.format(parent))

        # LOGGER.info('Returning {} ({}) as root'.format(self, type(self)))
        return self

    @property
    def label(self):
        core_name = self.naming_convention.get_core_name(self.nodeName())
        return ''.join(
            [_ for _ in (core_name, self.increment.get()) if _])

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name.get())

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
        full_attribute = '{}.{}'.format(node, attribute_name)
        LOGGER.info('Getting attribute: {}...'.format(full_attribute))
        return pm.Attribute(full_attribute)

    def get_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Pymel Attribute of self
        :rtype: pm.Attribute
        """
        return self.get_any_attribute(self, attribute_name)

    def get_root_attribute(self, attribute_name):
        """
        :param attribute_name: attribute name
        :type attribute_name: str
        :return: a Pymel Attribute of self.root
        :rtype: pm.Attribute
        """
        return self.get_any_attribute(self.root, attribute_name)

    @staticmethod
    def is_valid_type(_type):
        """
        Check if the _type exists in the list of possible types
        :param _type: string
        :return: boolean
        """
        if _type not in PymelLimb.AttributesEnum.MULTI_ATTRIBUTES:
            # LOGGER.info('_type : {}, is not a valid type'.format(_type))
            return False
        else:
            return True

    def _set_maya_joint_type_label(self, new_type):
        """
        Synchronize maya joint type label built in attribute's value with
        given new limb_type and update otherType attribute if given new_type
        does not exist in the built in enum list and get_joint_type_index
        function returns index 18
        :param new_type: Pymonk limb type (in lower snake case)
        :type new_type: str
        """
        if new_type[0].isupper():
            raise NameError('Expected lower case new_type, got {}.'.format(
                new_type))
        index = get_joint_type_index(new_type)
        # LOGGER.info('Setting index {} for new_type {}'.format(index, new_type))
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    # def set_side(self, side_name):
    #     """
    #     Set pymel_limb's side value
    #     :param side_name:
    #     :type side_name:
    #     :return:
    #     :rtype:
    #     """
    #     # Replace side None with Center
    #     if side_name is None:
    #         side_name = 'Center'
    #
    #     if not isinstance(side_name, string_types):
    #         raise TypeError('Expected a side_name of type str, '
    #                         'got {}'.format(type(string_types)))
    #
    #     LOGGER.info('side_name: {} ({})'.format(side_name, type(side_name)))
    #
    #     # Check if given side is a valid naming_convention side
    #     valid_sides = self.naming_convention.valid_sides
    #     if side_name.lower() not in valid_sides:
    #         raise NameError(
    #             'Expected a side named.lower() in {}, got {}'.format(
    #                 valid_sides, side_name.lower()))
    #
    #     LOGGER.info('Setting side_name {} for self {}'.format(side_name, self))
    #     # self.limb_side.set(side_name)
    #
    #     side_index = self.side.getEnums().get(side_name.capitalize())
    #     LOGGER.info('side_index {} ({})'.format(side_index, type(side_index)))
    #
    #     if side_index is None:
    #         raise ValueError(
    #             'expected a side_index of type int from {}, got {} ({}).'
    #             .format(side_name, side_index, type(side_index)))
    #     self.side.set(side_index)
    #     LOGGER.info('self.side: {}'.format(self.side.get()))
    #     LOGGER.info('side_name: {}'.format(self.get_side_name()))

    def set_asset_name(self, asset_name, indent=0):
        ind = Indent(indent)
        # LOGGER.info('{}Setting asset_name {} ({}) on pymel_limb {}...'.format(
        #     ind.nt(), asset_name, type(asset_name), self))

        if not isinstance(asset_name, string_types):
            raise TypeError(
                'Expected an asset_name of type {}, got {}'.format(
                    string_types, type(asset_name)))

        if self.otherType.get() != PymonkEnum.ROOT:
            raise TypeError(
                'Expected a \'{0}\', got {1}. Asset name can only be set on'
                'PymelLimbs of type \'{0}\''.format(
                    PymonkEnum.ROOT, self.otherType.get()))
        self.addAttr(PymonkEnum.ASSET_NAME, dataType="string")
        self.asset_name.set(asset_name)
        # LOGGER.info('{}asset_name: {}'.format(ind.nt(1), self.asset_name.get()))

    def initialize(self, limb_settings, global_index=None, asset_name=None):
        """
        Initialize pymel_limb with every mandatory settings
        :param limb_settings: Limb settings instance
        :type limb_settings: Limb
        :param global_index:
        :type global_index: int
        :param asset_name:
        :type asset_name: str
        """
        naming_convention_name = limb_settings.naming_convention_name
        side = limb_settings.side
        color = limb_settings.color
        segments = limb_settings.segments
        ik_fk = limb_settings.ik_fk
        orient_switch = limb_settings.orient_switch
        graph_position = limb_settings.graph_position
        graph_offset = limb_settings.graph_offset
        limb_type = limb_settings.limb_type

        self.naming_convention_name.set(naming_convention_name)
        # if side is None:
        #     self.side.set_side(side)
        # else:
        self.side.set(str(side).capitalize())
        self.color.set(color)
        self._set_maya_joint_type_label(limb_type)

        if limb_type == PymonkEnum.ROOT:
            if not asset_name:
                raise AssetNameError('Expected an asset_name, got {}'.format(
                    asset_name))
            self.set_asset_name(asset_name)
            self.addAttr(AttributesEnum.GUIDES_GRP, multi=True)
            self.addAttr(AttributesEnum.GUIDE_HELPERS_GRP, multi=True)
            self.drawStyle.set(1)
        else:
            if asset_name:
                raise AssetNameError(
                    'Expected asset_name None for any other limb than {}, got: '
                    '{}.'.format(PymonkEnum.ROOT, asset_name))
            self.drawStyle.set(1)

        LOGGER.info(
            'Applying global_index: {} on {}'.format(global_index, self))
        # self.get_attribute(AttributesEnum.GLOBAL_INDEX).set(global_index)
        # self.get_attribute(AttributesEnum.GRAPH_POSITION).set(graph_position)
        # self.get_attribute(AttributesEnum.GRAPH_OFFSET).set(graph_offset)
        # self.get_attribute(AttributesEnum.SEGMENTS).set(segments)
        # self.get_attribute(AttributesEnum.IK_FK).set(ik_fk)
        # self.get_attribute(AttributesEnum.ORIENT_SWITCH).set(orient_switch)

        if global_index is None:
            raise ValueError('Expected a global_index of type int, '
                             'got {}'.format(global_index))
        self.global_index.set(global_index)
        self.graph_position.set(graph_position)
        self.graph_offset.set(graph_offset)
        self.segments.set(segments)
        self.ik_fk.set(ik_fk)
        self.orient_switch.set(orient_switch)
        # LOGGER.info('Initialized {}'.format(self))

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

    def get_parent(self):
        LOGGER.info('Listing {} relatives...'.format(self))
        parent_relatives = pm.listRelatives(self, type=PymelLimb, p=True)
        LOGGER.info('parent_relatives: {}'.format(parent_relatives))
        if not parent_relatives:
            return None
        if len(parent_relatives) > 1:
            raise IndexError('Expected only one parent relative for {}, '
                             'got {}'.format(self, parent_relatives))
        return parent_relatives[0]

    def get_children(self, ad=False):
        relatives = pm.listRelatives(self, type=PymelLimb, allDescendents=ad)
        # LOGGER.debug('relatives: {} ({})'.format(relatives, type(relatives)))
        return relatives

    def get_connected_elements(self, attribute_name):
        """
        :param attribute_name: attribute name to search connections from
        :type attribute_name: str
        :return: all connections from given attribute or None
        :rtype: list
        :raise IndexError: if no connection is found from given attribute
        """
        try:
            attribute = self.get_attribute(attribute_name)
            return pm.listConnections(attribute, d=True, s=False)
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))
            return None

        # if pm.hasAttr(self, attribute_name):
        #     return pm.listConnections(attribute, d=True, s=False)
        # else:
        #     return None
        # connections = pm.listConnections(attribute, d=True, s=False)
        # if not connections:
        #     raise IndexError('Expected a connected guides_grp, '
        #                      'got {}'.format(connections))
        # return connections

    # def get_connections(self, attribute_name):
    #     if pm.hasAttr(self, attribute_name):
    #         return pm.listConnections(
    #             self.get_attribute(self, attribute_name), d=True, s=False)
    #     else:
    #         return None

    def get_connected_element(self, attribute_name):
        """
        :param attribute_name: attribute name to search a connection from
        :type attribute_name: str
        :return: first and unique connection found from given attribute
        :rtype: Pymel Maya Node
        :raise IndexError: if given attribute has more than one node connected
        """
        connections = self.get_connected_elements(attribute_name)
        if len(connections) > 1:
            raise IndexError(
                'Expected a single connection in attribute named {}, '
                'got {}'.format(
                    attribute_name, len(connections)))
        return connections[0]

    def get_guides_grp(self):
        """
        root only
        :return: list of maya nodes connected to the guides_grp attribute
        :rtype: list
        """
        return self.root.get_connected_element(AttributesEnum.GUIDES_GRP)

    def get_guide_helpers_grp(self):
        """
        root only
        :return: single maya node connected to the guides_grp attribute
        :rtype: Pymel Maya Node
        """
        return self.root.get_connected_element(AttributesEnum.GUIDE_HELPERS_GRP)

    def get_guides(self):
        return self.get_connected_elements(AttributesEnum.GUIDES)

    def get_followers(self):
        return self.get_connected_elements(AttributesEnum.FOLLOWER_GUIDES)

    def get_base_guide(self):
        return self.get_guides()[0]

    def get_split_guides(self):
        return self.get_guides()[1:-2]

    def get_up_guide(self):
        guides = self.get_guides()
        if len(guides) < 2:
            return None
        up_guide = guides[-1]
        if not pm.objExists(up_guide.up):
            raise UpGuideError('Up guide {} has no up attribute'.format(
                up_guide))
        return up_guide

    def get_tip_guide(self):
        try:
            tip_guide = self.get_guides()[-2]
        except IndexError:
            return None
        if not pm.objExists(tip_guide.tip):
            raise TipGuideError('Tip guide {} has no tip attribute'.format(
                tip_guide))
        return tip_guide

    def get_follower_guides(self):
        return self.get_connected_elements(AttributesEnum.FOLLOWER_GUIDES)

    def get_guide_system_nodes(self):
        return self.get_connected_elements(AttributesEnum.GUIDE_SYSTEM_NODES)

    def get_controllers(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS)

    def get_controllers_mirror(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS_MIRROR)

    def get_ik_controllers(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS_IK)

    def get_ik_controllers_mirror(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS_MIRROR_IK)

    def get_fk_controllers(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS_FK)

    def get_fk_controllers_mirror(self):
        return self.get_connected_elements(AttributesEnum.CONTROLLERS_MIRROR_FK)

    def get_skin_joints(self):
        return self.get_connected_elements(AttributesEnum.SKIN_JOINTS)

    def get_skin_joints_mirror(self):
        return self.get_connected_elements(AttributesEnum.SKIN_JOINTS_MIRROR)

    def get_ik_joints(self):
        return self.get_connected_elements(AttributesEnum.IK_JOINTS)

    def get_ik_joints_mirror(self):
        return self.get_connected_elements(AttributesEnum.IK_JOINTS_MIRROR)

    def get_system_nodes(self):
        return self.get_connected_elements(AttributesEnum.SYSTEM_NODES)

    def get_system_nodes_mirror(self):
        return self.get_connected_elements(AttributesEnum.SYSTEM_NODES_MIRROR)

    def get_ik_snap(self):
        return self.get_connected_elements(AttributesEnum.IK_SNAP)

    def get_ik_snap_mirror(self):
        return self.get_connected_elements(AttributesEnum.IK_SNAP_MIRROR)

    def get_ik(self):
        return self.get_connected_elements(AttributesEnum.IK)

    def get_fk(self):
        return self.get_connected_elements(AttributesEnum.FK)

    def get_fk_mirror(self):
        return self.get_connected_elements(AttributesEnum.FK_MIRROR)

    def get_ik_mirror(self):
        return self.get_connected_elements(AttributesEnum.IK_MIRROR)

    def delete_attr(self, attr):
        if pm.hasAttr(self, attr):
            LOGGER.info('self : {}'.format(self))
            LOGGER.info('attr : {}'.format(attr))
            LOGGER.info('pm.hasAttr(self, attr) : {}'.format(pm.hasAttr(self, attr)))
            self.deleteAttr(attr)

    def reset_multi_attr(self, node_type):
        """
        reset an attribute from a limb loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        attribute_name = node_type
        self.deleteAttr(attribute_name)
        self.addAttr(attribute_name, multi=True)

    def connect_element(
            self, element, attribute_name,
            element_plug_attribute_name=AttributesEnum.PYMEL_LIMB_PLUG):
        if not element:
            raise ValueError('Expected a Maya node element, got {}'.format(
                element))
        if not attribute_name:
            raise ValueError('Expected an attribute_name, got {}'.format(
                attribute_name))
        if not isinstance(attribute_name, string_types):
            raise ValueError(
                'Expected an attribute_name of type {}, got {}'.format(
                    type(attribute_name), string_types))

        LOGGER.info('Connecting element into attribute name...')
        LOGGER.info('element: {}'.format(element))
        LOGGER.info('attribute_name: {}'.format(attribute_name))
        # source attribute (PymelLimb)
        pymel_attr = self.get_attribute(attribute_name)
        index = len(pymel_attr.get())

        # destination attribute (element)

        try:
            element_plug_attribute = self.get_any_attribute(
                element, element_plug_attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.warning('{}, adding it.'.format(e))
            element_plug_attribute = add_attr(element, attr_type='bool',
                                              ln=element_plug_attribute_name)

        LOGGER.info('pm.connectAttr({}[{}], {})'.format(
            pymel_attr, index, element_plug_attribute))
        pm.connectAttr(pymel_attr[index], element_plug_attribute)

    def add_follower(self, follower):
        follower_attribute_name = AttributesEnum.FOLLOWER_GUIDES
        try:
            self.get_attribute(follower_attribute_name)
        except pm.MayaAttributeError as e:
            LOGGER.warning('{}, adding it.'.format(e))
            # add_attr(self, attr_type='multi', ln=attribute_name)
            LOGGER.info('self.addAttr({}, multi=True)'.format(
                follower_attribute_name))
            self.addAttr(follower_attribute_name, multi=True)
            follower_attribute = self.get_attribute(follower_attribute_name)
            LOGGER.info('follower_attribute: {})'.format(follower_attribute))
        self.connect_element(
            follower, follower_attribute_name,
            element_plug_attribute_name=AttributesEnum.FOLLOWER_PLUG)


virtualClasses.register(PymelLimb, nameRequired=False)
