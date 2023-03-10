from six import string_types

import pymel.core as pm
from pymel.internal.factories import virtualClasses

from smks_core.logging import SPACE
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.joints import get_joint_type_index
from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limb_settings.limb_exceptions import \
    AssetNameError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    TipGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    UpGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingRootError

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
        ):
            if _ == AttributesEnum.SEGMENTS:
                # Set Min Value
                new_node.addAttr(_, attributeType='short',
                                 hasMinValue=True, minValue=1)
            else:
                new_node.addAttr(_, attributeType='short')
            new_node.setAttr(_, lock=True)

        # bool attributes
        for _ in (
                AttributesEnum.IK_FK,
                AttributesEnum.ORIENT_SWITCH
        ):
            new_node.addAttr(_, attributeType='bool', dv=False)
            new_node.setAttr(_, lock=True)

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

        # short3 attributes
        for _ in (AttributesEnum.AIM_VECTOR, AttributesEnum.UP_VECTOR,
                  AttributesEnum.DIRECTION, AttributesEnum.UP_DIRECTION):
            attribute_type = 'short3'
            new_node.addAttr(_, attributeType=attribute_type)
            new_node.addAttr(
                '{}_x'.format(_), attributeType=attribute_type[:-1],
                parent=_)
            new_node.addAttr(
                '{}_y'.format(_), attributeType=attribute_type[:-1],
                parent=_)
            new_node.addAttr(
                '{}_z'.format(_), attributeType=attribute_type[:-1],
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
                AttributesEnum.GUIDE_JOINTS,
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
            return parent.root
        else:
            if self.otherType.get() == PymonkEnum.ROOT:
                return self
            else:
                raise MissingRootError(f'{self} seem to be the top limb but '
                                       f'is not of type {PymonkEnum.ROOT}.')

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
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    def set_asset_name(self, asset_name):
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
        raise DeprecationWarning('Please use Initializer class')
        # naming_convention_name = limb_settings.naming_convention_name
        # side = limb_settings.side
        # color = limb_settings.color
        # segments = limb_settings.segments
        # ik_fk = limb_settings.ik_fk
        # orient_switch = limb_settings.orient_switch
        # graph_position = limb_settings.graph_position
        # graph_offset = limb_settings.graph_offset
        # limb_type = limb_settings.limb_type
        # aim_vector = limb_settings.aim_vector
        # up_vector = limb_settings.up_vector
        # direction = limb_settings.direction
        # up_direction = limb_settings.up_direction

        # self.naming_convention_name.set(naming_convention_name)
        # LOGGER.debug(f'side: {side}')
        # if side.lower() == 'explicit_center':
        #     side = 'Center'
        # LOGGER.debug(f'side: {side}')
        # self.side.set(str(side).capitalize())
        # self.color.set(color)
        # self._set_maya_joint_type_label(limb_type)
        #
        # if limb_type == PymonkEnum.ROOT:
        #     if not asset_name:
        #         raise AssetNameError('Expected an asset_name, got {}'.format(
        #             asset_name))
        #     self.set_asset_name(asset_name)
        #     # self.addAttr(AttributesEnum.GUIDES_GRP, multi=True)
        #     # self.addAttr(AttributesEnum.GUIDE_JOINTS_GRP, multi=True)
        #     # self.addAttr(AttributesEnum.GUIDE_HELPERS_GRP, multi=True)
        #     self.drawStyle.set(1)
        # elif limb_type == PymonkEnum.EYE:
        #     create_axes_locator_shape(self)
        #     self.addAttr(
        #         'definition', attributeType='short',
        #         hasMinValue=True, minValue=1, dv=limb_settings.definition)
        # else:
        #     if asset_name:
        #         raise AssetNameError(
        #             'Expected asset_name None for any other limb than {}, got: '
        #             '{}.'.format(PymonkEnum.ROOT, asset_name))
        #     self.drawStyle.set(1)
        #
        # if global_index is None:
        #     raise ValueError('Expected a global_index of type int, '
        #                      'got {}'.format(global_index))
        #
        # settings = (
        #     (AttributesEnum.GLOBAL_INDEX, global_index),
        #     (AttributesEnum.GRAPH_POSITION, graph_position),
        #     (AttributesEnum.GRAPH_OFFSET, graph_offset),
        #     (AttributesEnum.SEGMENTS, segments),
        #     (AttributesEnum.IK_FK, ik_fk),
        #     (AttributesEnum.ORIENT_SWITCH, orient_switch),
        #     (AttributesEnum.AIM_VECTOR, aim_vector),
        #     (AttributesEnum.UP_VECTOR, up_vector),
        #     (AttributesEnum.DIRECTION, direction),
        #     (AttributesEnum.UP_DIRECTION, up_direction)
        # )
        # for attr_name, value in settings:
        #     attr = self.get_attribute(attr_name)
        #     attr.set(lock=False)
        #     attr.set(value, lock=True)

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

    @property
    def is_sided(self):
        return self.side.get() in (1, 2)

    def get_parent(self):
        parent_relatives = pm.listRelatives(self, type=PymelLimb, p=True)
        if not parent_relatives:
            return None
        if len(parent_relatives) > 1:
            raise IndexError('Expected only one parent relative for {}, '
                             'got {}'.format(self, parent_relatives))
        return parent_relatives[0]

    def get_children(self, ad=False):
        relatives = pm.listRelatives(self, type=PymelLimb, allDescendents=ad)
        return relatives

    def get_connected_elements(self, attribute_name):
        """
        :param attribute_name: attribute name to search connections from
        :type attribute_name: str
        :return: all connections from given attribute or None
        :rtype: list
        :raise IndexError: if no connection is found from given attribute
        """
        # try:
        attribute = self.get_attribute(attribute_name)
        LOGGER.debug('Getting connected elements from attribute: {}'.format(
            attribute))
        return pm.listConnections(attribute, d=True, s=False)
        # except pm.MayaAttributeError as e:
        #     LOGGER.error(str(e))
        #     return None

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
        if not connections:
            raise ConnectionError(
                'No connection found from attribute named \'{}\''.format(
                    attribute_name))
        if len(connections) > 1:
            raise IndexError(
                'Expected a single connection in attribute named \'{}\', '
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

    def get_guide_joints_grp(self):
        """
        root only
        :return: single maya node connected to the guides_grp attribute
        :rtype: Pymel Maya Node
        """
        return self.root.get_connected_element(AttributesEnum.GUIDE_JOINTS_GRP)

    def get_guide_helpers_grp(self):
        """
        root only
        :return: single maya node connected to the guides_grp attribute
        :rtype: Pymel Maya Node
        """
        return self.root.get_connected_element(AttributesEnum.GUIDE_HELPERS_GRP)

    def get_guides(self):
        return self.get_connected_elements(AttributesEnum.GUIDES)

    def get_guide_joints(self):
        return self.get_connected_elements(AttributesEnum.GUIDE_JOINTS)

    def get_followers(self):
        return self.get_connected_elements(AttributesEnum.FOLLOWER_GUIDES)

    def get_leader(self):
        try:
            attribute = self.get_attribute(AttributesEnum.FOLLOWER_PLUG)
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))
            return None
        leaders = pm.listConnections(attribute, s=True, d=False)
        if not leaders:
            return None
        if len(leaders) > 1:
            raise IndexError('Expected a single leader, got {}'.format(leaders))
        return leaders[0]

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

    def get_multi_attributes(self):
        multi_attributes = []
        for attr in pm.listAttr(self, ud=True):
            LOGGER.debug(attr)
            attribute = pm.Attribute(f'{self}.{attr}')
            attr_type = pm.getAttr(attribute, type=True)
            LOGGER.debug(f'{SPACE}{attribute}: type: {attr_type}')
            if attr_type == 'TdataCompound':
                multi_attributes.append(attr)
        return multi_attributes

    def delete_attr(self, attr):
        """
        delete given attribute
        :param attr: attribute name
        :type attr: str
        """
        attribute = pm.Attribute(f'{self}.{attr}')
        if pm.objExists(attribute):
            connected_elements = self.get_connected_elements(attr)
            if connected_elements:
                connected_node = connected_elements[-1]
                children = pm.listRelatives(connected_node)
                for child in children:
                    if pm.hasAttr(child, AttributesEnum.LIMB_PART_TYPE):
                        connections = pm.listConnections(
                                f'{child}.{AttributesEnum.LIMB_PART_TYPE}',
                                s=True)
                        if connections:
                            child_limb = connections[0]
                            if child_limb != self:
                                pm.parent(child, w=True)

            if pm.getAttr(f'{self}.{attr}', mi=True) is not None:
                for i, multi_indice in enumerate(
                        pm.getAttr(f'{self}.{attr}', multiIndices=True)):
                    if len(pm.listConnections(f'{self}.{attr}[{i}]')):
                        connected_node = pm.listConnections(
                            f'{self}.{attr}[{i}]')
                        pm.delete(connected_node)
            self.deleteAttr(attr)

    def reset_multi_attr(self, node_type):
        """
        reset an attribute from a limb loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        attribute_name = node_type
        self.delete_attr(attribute_name)
        self.addAttr(attribute_name, multi=True)

    def delete_limb_elements(self, attribute_name):
        """
        Delete limb elements connected to an attribute with given attribute_name
        :param attribute_name: name of the attribute to delete connections from
        :type attribute_name: str
        """
        attribute = pm.Attribute(f'{self}.{attribute_name}')
        if not pm.addAttr(attribute, q=True, multi=True):
            raise AttributeError(f'Only attributes of type multi should be '
                                 f'deleted. {attribute} should be skipped.')
        elements = self.get_connected_elements(attribute_name)
        LOGGER.info(f'Deleting {len(elements)} limb_elements from'
                    f' {self}.{attribute_name} ('
                    f'{pm.getAttr(attribute, type=True)})...')
        for element in elements:
            LOGGER.debug(f'{SPACE}- {element}')
        pm.delete(elements)
        self.reset_multi_attr(attribute_name)

    # def add_label_attr(self, label):
    #     self.addAttr(label, at='bool')
    #
    # def connect_label_element(self, element, label):
    #     if not element:
    #         raise ValueError('Expected a Maya node element, got {}'.format(
    #             element))
    #     if not label:
    #         raise ValueError('Expected an attribute_name, got {}'.format(
    #             label))
    #     if not isinstance(label, string_types):
    #         raise ValueError(
    #             'Expected an attribute_name of type {}, got {}'.format(
    #                 type(label), string_types))
    #
    #     try:
    #         pymel_attr = self.get_attribute(attribute_name)

    def add_attribute(self, attribute_name, multi=True):
        """
        Add a new multi attribute for element connection to PymelLimb
        :return: pymel instance of an attribute
        :rtype: pm.Attribute
        """
        # LOGGER.info(f'Adding attribute {attribute_name}...')
        # try:
        #     raise RuntimeError('TMP')
        # except:
        #     traceback.print_exc()
        if multi:
            self.addAttr(attribute_name, multi=multi)
        else:
            self.addAttr(attribute_name, at='bool')
        return self.get_attribute(attribute_name)

    def _connect_element(
            self, element, attribute_name,
            element_plug_attribute_name=AttributesEnum.LIMB_PART_TYPE,
            multi=False):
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
        # source attribute (PymelLimb)
        index = None
        try:
            pymel_attr = self.get_attribute(attribute_name)
            if multi:
                index = len(pymel_attr.get())
        except pm.MayaAttributeError:
            pymel_attr = self.add_attribute(attribute_name, multi=multi)
            if multi:
                index = 0

        # destination attribute (element)
        try:
            element_plug_attribute = self.get_any_attribute(
                element, element_plug_attribute_name)
            existing_connections = self.get_connected_elements(attribute_name)
            LOGGER.debug(f'element: {element}')
            LOGGER.debug(f'existing_connections: {existing_connections}')
            if element in existing_connections:
                message = (
                    f'element {element} is already connected to {pymel_attr}.'
                    'Skipping connection.')
                # raise RuntimeError(message)
                LOGGER.warning(message)
                return
        except pm.MayaAttributeError:
            element_plug_attribute = add_attr(element, attr_type='bool',
                                              ln=element_plug_attribute_name)
        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            if not pm.addAttr(pymel_attr, q=True, multi=True):
                raise AttributeError(f'Cannot connect {pymel_attr} >'
                                     f' {element_plug_attribute}.\n'
                                     f'({pymel_attr} is non-multi)')
            pm.connectAttr(pymel_attr[index], element_plug_attribute)
        else:
            if pm.addAttr(pymel_attr, q=True, multi=True):
                raise AttributeError(f'Cannot connect {pymel_attr} >'
                                     f' {element_plug_attribute}.\n'
                                     f'({pymel_attr} is multi)')
            pm.connectAttr(pymel_attr, element_plug_attribute)

    def connect_multi_element(
            self, element, attribute_name,
            element_plug_attribute_name=AttributesEnum.LIMB_PART_TYPE
    ):
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=True)

    def connect_single_element(
            self, element, attribute_name,
            element_plug_attribute_name=AttributesEnum.LIMB_PART_LABEL):
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=False)

    def add_follower(self, follower):
        follower_attribute_name = AttributesEnum.FOLLOWER_GUIDES
        try:
            self.get_attribute(follower_attribute_name)
        except pm.MayaAttributeError:
            self.addAttr(follower_attribute_name, multi=True)
        self.connect_multi_element(
            follower, follower_attribute_name,
            element_plug_attribute_name=AttributesEnum.FOLLOWER_PLUG)


virtualClasses.register(PymelLimb, nameRequired=False)
