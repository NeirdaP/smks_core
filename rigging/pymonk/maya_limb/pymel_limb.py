from six import string_types

import maya.cmds as cmds
import pymel.core as pm
from pymel.internal.factories import virtualClasses

from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.create import shape
from smks_core.rigging import rig_tools
from smks_core.utils.maya.attributes import add_attr
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.maya_limb.builder.maya_tools import get_joint_type_index
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.limb_settings.base_limb.limb_exceptions import \
    AssetNameError


class PymelLimb(pymel_tools.CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limb.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    class AttributesEnum():
        # Short integer  attributes
        GLOBAL_INDEX = 'global_index'
        INCREMENT = 'increment'
        SEGMENTS = 'segments'
        # Graph Attributes (2D)
        # GRAPH_OFFSET = 'graph_offset'
        GRAPH_POSITION = 'graph_position'
        GRAPH_OFFSET = 'graph_offset'
        GRAPH_SIZE = 'graph_size'
        GRAPH_DIRECTION = 'graph_direction'
        # String attributes
        COLOR = 'color'
        NAMING_CONVENTION_NAME = 'naming_convention_name'

        GUIDES = 'guides'
        GUIDE_SYSTEM_NODES = 'guide_system_nodes'
        CONTROLLERS = 'controllers'
        SKIN_JOINTS = 'skin_joints'
        SYSTEM_NODES = 'system_nodes'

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
            cls.AttributesEnum.GLOBAL_INDEX,
            cls.AttributesEnum.INCREMENT,
            cls.AttributesEnum.SEGMENTS
        ):
            if _ == cls.AttributesEnum.SEGMENTS:
                # Set Min Value
                new_node.addAttr(_, attributeType='short',
                                 hasMinValue=True, minValue=1)
            else:
                new_node.addAttr(_, attributeType='short')

        # string attributes
        for _ in (
            cls.AttributesEnum.COLOR,
            cls.AttributesEnum.NAMING_CONVENTION_NAME
        ):
            new_node.addAttr(_, dataType="string")

        # double2 attributes
        for _ in (
            cls.AttributesEnum.GRAPH_POSITION,
            cls.AttributesEnum.GRAPH_OFFSET,
            cls.AttributesEnum.GRAPH_SIZE,
            cls.AttributesEnum.GRAPH_DIRECTION
        ):
            attribute_type = 'double2'
            new_node.addAttr(_, attributeType=attribute_type)
            new_node.addAttr(
                '{}_x'.format(_), attributeType=attribute_type[:-1],
                parent=_)
            new_node.addAttr(
                '{}_y'.format(_), attributeType=attribute_type[:-1],
                parent=_)

        for _ in (
            cls.AttributesEnum.GUIDES,
            cls.AttributesEnum.GUIDE_SYSTEM_NODES,
            cls.AttributesEnum.CONTROLLERS,
            cls.AttributesEnum.SKIN_JOINTS,
            cls.AttributesEnum.SYSTEM_NODES
        ):
            new_node.addAttr(_, multi=True)

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @property
    def root(self):
        """
        Return the root element of the chain (Bottom-up method)
        :return: root PymelLimb
        :rtype: PymelLimb
        """
        parent = self.getParent()
        if isinstance(parent, PymelLimb):
            LOGGER.info('parent {} is a LimbLoc...'.format(parent))
            return parent.root
        elif not isinstance(parent, PymelLimb):
            LOGGER.info('parent {} is not a LimbLoc.'.format(self))

        LOGGER.info('Returning {} ({}) as root'.format(self, type(self)))
        return self

    def get_children(self):
        relatives = pm.listRelatives(self, type=PymelLimb)
        LOGGER.info('relatives: {} ({})'.format(relatives, type(relatives)))
        return relatives

    @property
    def label(self):
        return ''.join(
            [_ for _ in (self.nodeName(), self.increment.get()) if _])

    @property
    def naming_convention(self):
        return get_convention(self.naming_convention_name.get())

    @staticmethod
    def is_valid_type(_type):
        """
        Check if the _type exists in the list of possible types
        :param _type: string
        :return: boolean
        """
        if _type not in PymelLimb.AttributesEnum.MULTI_ATTRIBUTES:
            LOGGER.info('_type : {}, is not a valid type'.format(_type))
            return False
        else:
            return True

    @staticmethod
    def mirror_element(l_name, r_name, tmp_grp_name):
        """
        Mirror an element by duplicating it and putting it in a group with
        scale X
        -1
        :param l_name: string
        :param r_name: string
        :param tmp_grp_name: string
        :return:
        """
        cmds.duplicate(l_name, n=r_name)
        if cmds.listRelatives(r_name, f=True, typ='transform') is not None:
            for i in range(0, len(cmds.listRelatives(r_name))):
                if r_name not in cmds.listRelatives(r_name)[i]:
                    cmds.delete(cmds.listRelatives(r_name, f=True)[i])
        cmds.transformLimits(
            r_name, etx=(False, False), ety=(False, False), etz=(False, False))
        cmds.group(n=tmp_grp_name, em=True)
        cmds.parent(r_name, tmp_grp_name)
        cmds.setAttr(tmp_grp_name + '.scaleX', -1)

    def add_axes_locator_shape(self):
        """
        Create and parent a triple coloured locator shape to given transform
        :return: new shapes
        :rtype: list
        """
        return shape.create_axes_locator_shape(self)

    def add_and_link_pymel_limb_attribute(self, maya_node_name, node_type):
        """
        Create an attribute 'pymel_limb_boolean' to the maya node and link it to
        the right parameter of the limb loc
        depending on the type.
        :type maya_node_name: string
        :type maya_node_name: string
        :param node_type:
        :type node_type:
        """
        maya_node_name = str(maya_node_name)
        LOGGER.info('maya_node_name: {} (type: {})'.format(
            maya_node_name, type(maya_node_name)))

        if not self.is_valid_type(node_type):
            raise TypeError('Expected a valid node_type, got {}'.format(
                node_type))

        index = len(cmds.getAttr(self.name() + '.' + node_type)[0])
        if not cmds.objExists('{}.{}'.format(maya_node_name,
                                             PymonkEnum.MEMBERS_ATTRIBUTE)):
            self.addAttr(
                longName=PymonkEnum.MEMBERS_ATTRIBUTE, attributeType='bool')

        connections = cmds.listConnections('{}.{}'.format(
            self, PymonkEnum.MEMBERS_ATTRIBUTE), d=False, s=True)
        if not connections:
            cmds.connectAttr(
                self.name() + '.' + node_type + '[' + str(index) + ']',
                '{}.{}'.format(self, PymonkEnum.MEMBERS_ATTRIBUTE))

    def link_null_nodes(self, base_name):
        """
        link all new null nodes to the limb loc
        :param base_name: string
        """
        for null_node in pm.ls(base_name + '*_null'):
            self.add_and_link_pymel_limb_attribute(
                str(null_node), self.AttributesEnum.SYSTEM_NODES)

    # def set_limb_type(self, limb_type):
    #     # self.limb_type.set(type_name)
    #     # LOGGER.info('Getting limb_model from type_name {}'.format(type_name))
    #     # limb_model_type = LIMB_CLASSES.get(type_name)
    #     # limb_model = limb_model_type()
    #     if not limb_type:
    #         raise TypeError('Expected a limb_model, got {}'.format(limb_model))
    #     LOGGER.info('limb_model: {}'.format(limb_type))
    #     self.limb_type.set(limb_type)
    #     # self.addAttr('guides_grp', at='bool')

    def set_maya_joint_type_label(self, new_type):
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
        LOGGER.info('Setting index {} for new_type {}'.format(index, new_type))
        self.setAttr('type', index)
        if index == 18:
            self.otherType.set(new_type)
        self.drawLabel.set(True)

    def set_side(self, side_name):
        """
        Set pymel_limb's side value
        :param side_name:
        :type side_name:
        :return:
        :rtype:
        """
        # Replace side None with Center
        if side_name is None:
            side_name = 'Center'

        if not isinstance(side_name, string_types):
            raise TypeError('Expected a side_name of type str, '
                            'got {}'.format(type(string_types)))

        LOGGER.info('side_name: {} ({})'.format(side_name, type(side_name)))

        # Check if given side is a valid naming_convention side
        valid_sides = self.naming_convention.valid_sides
        if side_name.lower() not in valid_sides:
            raise NameError(
                'Expected a side named.lower() in {}, got {}'.format(
                    valid_sides, side_name.lower()))

        LOGGER.info('Setting side_name {} for self {}'.format(side_name, self))
        # self.limb_side.set(side_name)

        side_index = self.side.getEnums().get(side_name.capitalize())
        LOGGER.info('side_index {} ({})'.format(side_index, type(side_index)))

        if side_index is None:
            raise ValueError(
                'expected a side_index of type int from {}, got {} ({}).'
                    .format(side_name, side_index, type(side_index)))
        self.side.set(side_index)
        LOGGER.info('self.side: {}'.format(self.side.get()))
        LOGGER.info('side_name: {}'.format(self.get_side_name()))

    # def set_naming_convention_name(self, naming_convention_name):
    #     if not isinstance(naming_convention_name, string_types):
    #         raise TypeError(
    #             'Expected a naming_convention_name of type {}, got {}'.format(
    #                 string_types, type(naming_convention_name)))
    #     self.naming_convention_name.set(naming_convention_name)

    def initialize(self, limb_settings):
        """
        Initialize pymel_limb with every mandatory settings
        :param limb_settings: Limb settings instance
        :type limb_settings: Limb
        """
        naming_convention_name = limb_settings.naming_convention_name
        side = limb_settings.side
        color = limb_settings.color
        graph_position = limb_settings.graph_position
        graph_offset = limb_settings.graph_offset
        limb_type = limb_settings.limb_type
        try:
            asset_name = limb_settings.asset_name
        except AttributeError:
            asset_name = None
        self.naming_convention_name.set(naming_convention_name)
        # if side is None:
        #     self.side.set_side(side)
        # else:
        self.side.set(str(side).capitalize())
        self.color.set(color)
        self.set_maya_joint_type_label(limb_type)

        if limb_type == PymonkEnum.ROOT:
            if not asset_name:
                raise AssetNameError('Expected an asset_name, got {}'.format(
                    asset_name))
            self.set_asset_name(asset_name)
        else:
            if asset_name:
                raise AssetNameError(
                    'Expected asset_name None for any other limb than {}, got: '
                    '{}.'.format(PymonkEnum.ROOT, asset_name))

        self.graph_position.set(graph_position)
        self.graph_offset.set(graph_offset)
        LOGGER.info('Initialized {}'.format(self))

    def set_asset_name(self, asset_name, indent=0):
        ind = Indent(indent)
        LOGGER.info('{}Setting asset_name {} ({}) on pymel_limb {}...'.format(
            ind.nt(), asset_name, type(asset_name), self))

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
        LOGGER.info('{}asset_name: {}'.format(ind.nt(1), self.asset_name.get()))

    # def get_type_name(self):
    #     """
    #     Return Enum label associated with current type enum index
    #     :return: Type Name (Root, Hip, Knee, Foot, etc...)
    #     :rtype: str, unicode or None
    #     """
    #     type_name = self.type.getEnums().get(self.type.get())
    #     if type_name == 'Other':
    #         return self.otherType.get()
    #     else:
    #         return type_name if type_name != 'None' else None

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
        parent_relatives = pm.listRelatives(self, type=PymelLimb, p=True)
        if not parent_relatives:
            return None
        if len(parent_relatives) > 1:
            raise IndexError('Expected only one parent relative for {}, '
                             'got {}'.format(self, parent_relatives))
        return parent_relatives[0]

    def add_guides_grp(self, guides_grp_attribute):
        """
        Connect given guides_grp_attribute to guides_grp attribute
        :param guides_grp_attribute: user defined boolean attribute
        :type guides_grp_attribute: pymel.core.general.Attribute
        :raise TypeError: if self.limb_type is not 'root'
        """
        limb_type = self.otherType.get()
        if not limb_type == 'root':
            raise TypeError(
                'add_guides_grp() method is only available for limb '
                'locators of type \'root\', got \'{}\'.'.format(limb_type))
        pm.connectAttr(self.guides_grp, guides_grp_attribute)

    def get_guides_grp(self):
        connections = pm.listConnections(self.guides_grp, d=True, s=False)
        if not connections:
            raise IndexError('Expected a connected guides_grp, '
                             'got {}'.format(connections))
        if len(connections) > 1:
            raise IndexError('Expected a single connection in guides_grp '
                             'attribute, got {}'.format(len(connections)))
        return connections[0]

    def add_slot_attribute(self, node):
        """
        Add a special slot attribute for connection to the pymel_limb
        :return:
        :rtype:
        """
        if not isinstance(node, pm.PyNode):
            raise TypeError('Expected a node of type PyNode, got: {}'.format(
                type(node)))
        slot_attribute = 'pymel_limb'
        # if self.hasattr(slot_attribute):
        #     raise AttributeError('node {} already has a {} '
        #                          'attribute.'.format(node, slot_attribute))
        # return node.addAttr(slot_attribute, attributeType='bool')
        LOGGER.info('node: {}'.format(node))
        return add_attr(node, 'bool', ln=slot_attribute)

    def connect_node(self, node, node_type, multi=False):
        """
        Connect given node to associated attribute
        :param node: Pymel Maya Node instance
        :type node: any type of Pymel Maya Node
        :param node_type: Name of the attribute to connect to
        :type node_type: str
        :param multi: state of the multi behavior (default is False)
        :type multi: boolean
        """
        if not isinstance(node, pm.PyNode):
            raise TypeError('Expected a node of type PyNode, got: {}'.format(
                type(node)))

        source_attr = '{}.{}'.format(self.name(), node_type)
        dest_attr = self.add_slot_attribute(node)
        LOGGER.info('source_attr: {}'.format(source_attr))
        LOGGER.info('dest_attr: {}'.format(dest_attr))
        if multi:
            # # Define the length of the multi attribute and use it to append
            # # new item to it at the proper index.
            # attr_length = len(pm.getAttr(source_attr))
            # source_attr = '{}[{}]'.format(source_attr, attr_length)
            # pm.connectAttr(source_attr, node.pymel_limb)
            pm.connectAttr(source_attr, dest_attr, nextAvailable=True)
        else:
            pm.connectAttr(source_attr, dest_attr)

    def add_guide(self, guide):
        """
        Connect given guide_attribute to an empty index of pymel_limb.guides
        :param guide: user defined boolean attribute
        :type guide: pymel.core.general.Attribute
        """
        # pm.connectAttr(self.guides[len(self.guides.get())], guide_attribute)
        self.connect_node(guide, self.AttributesEnum.GUIDES, multi=True)

    def get_guides(self):
        return pm.listConnections(self.guides, d=True, s=False)

    def get_guide_system_nodes(self):
        return pm.listConnections(self.guide_system_nodes, d=True, s=False)

    def get_controllers(self):
        return pm.listConnections(self.controllers, d=True, s=False)

    def get_skin_joints(self):
        return pm.listConnections(self.skin_joints, d=True, s=False)

    def get_system_nodes(self):
        return pm.listConnections(self.system_nodes, d=True, s=False)

    # def get_graph_dict(self):
    #     """
    #     Get a hierarchy dict including data that the graph requires to draw
    #     any character limbs
    #     :return: a recursive dict including limb data and children data dict
    #     :rtype: dict
    #     """
    #     graph_dict = {
    #         'pymel_limb': self,
    #         'label': self.nodeName(),
    #         'offset': self.graph_offset.get(),
    #         'position': self.graph_position.get(),
    #         'direction': self.graph_direction.get(),
    #         'color': self.color.get()
    #     }
    #
    #     pymel_limb_children = self.get_children()
    #     children_list = []
    #     if pymel_limb_children:
    #         for child_loc in pymel_limb_children:
    #             children_list.append(child_loc.get_graph_dict())
    #         graph_dict['children'] = children_list
    #     LOGGER.info('self.otherType.get(): {}'.format(self.otherType.get()))
    #     return {self.otherType.get(): graph_dict}
    #
    # def get_graph_info(self):
    #     color = self.color.get()
    #     label = self.nodeName()
    #     return color, label

    def get_pymel_limb_attribute_connections(self, attribute_name):
        """
        Get a list of all nodes connected to pymel_limb.attribute_name
        :return: list of connected maya nodes
        :rtype: list
        """
        # if self.is_valid_type(attribute_name):
        return pm.listConnections(
            '{}.{}'.format(self.name(), attribute_name), d=True, s=False)

    def get_pymel_limb_attribute_single_connection(self, attribute_name):
        """
        Get the single node connected to pymel_limb.attribute_name
        :return: list of maya nodes
        """
        connections = self.get_pymel_limb_attribute_connections(attribute_name)
        if len(connections) > 1:
            raise IndexError('Expected a single connection, got {}'.format(
                len(connections)))
        return connections[0]

    def get_all_connections(self):
        """
        Get all the nodes connected to the limb loc
        :return: list of maya nodes
        """
        list_type = [self.AttributesEnum.GUIDES,
                     self.AttributesEnum.CONTROLLERS,
                     self.AttributesEnum.SKIN_JOINTS,
                     self.AttributesEnum.SKIN_JOINTS]
        connections_dict = {}
        for type in list_type:
            connections_dict[type] = self.get_pymel_limb_connections(type)
        return connections_dict

    def get_r_name(self, name):
        """
        function that return the corresponding name for the right side
        :param name: string
        :return: string
        """
        # checks if the name starts with l_ (usually the case) and if it is,
        # just changes the first character into r
        if name.startswith('l_'):
            r_name = name[1:]
            return 'r' + r_name
        else:
            return 'r_' + name

    def connect_new_limbs(self, jnt, ctrl):
        """
        Is used when a new limb is created : apply cancel null and link the new
        nodes to the limb loc
        :param jnt: pymel instance
        :param ctrl: pymel instance
        """
        rig_tools.add_cancel_null(ctrl)
        rig_tools.connect_items(jnt, ctrl)

        self.add_and_link_pymel_limb_attribute(jnt.name(),
                                               self.AttributesEnum.SKIN_JOINTS)
        self.add_and_link_pymel_limb_attribute(ctrl.name(),
                                               self.AttributesEnum.CONTROLLERS)

        base_name = ctrl.replace('_anim', '')
        self.link_null_nodes(base_name)

    def reset_multi_attr(self, node_type):
        """
        reset an attribute from a limb loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        attribute_name = node_type
        self.deleteAttr(attribute_name)
        self.addAttr(attribute_name, multi=True)

    def delete_nodes(self, node_type):
        """
        delete all the nodes of a certain category linked to this pymel_limb
        :param node_type: string
        """
        nodes = self.get_pymel_limb_connections(node_type)
        if not nodes:
            raise AttributeError('No node seem to be connected to {}.{}'.format(
                self, node_type))
        for node in nodes:
            try:
                cmds.delete(node)
            except Exception as e:
                raise e

    def create_asset_guides(self, limb_loc, rebuild=False):
        """
        Create entire character's guides
        :param limb_loc: root loc instance
        :type limb_loc: LimbLoc
        :param rebuild: rebuild state (True/False)
        :type rebuild: boolean
        """
        self.create_limb_guides(limb_loc, rebuild=rebuild)
        children = limb_loc.children()
        if children:
            for child in children:
                LOGGER.info('Building {} guides...'.format(child))
                self.create_asset_guides(child, rebuild=rebuild)

    def set_preset(self):
        """
        Apply a preset (biped, quadruped, etc...) to character through its root
        """
        self.add_child_limb(self.pymel_limb)

virtualClasses.register(PymelLimb, nameRequired=False)
