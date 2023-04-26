import traceback

from six import string_types

import pymel.core as pm
from pymel.internal.factories import virtualClasses

from smks_core.logging import SPACE, Indent
from smks_core.utils.maya import pymel_tools
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.exceptions import AttributeNameError
from smks_core.utils.maya.joints import get_joint_type_index
from smks_core.logging import LOGGER
from smks_core.naming_conventions import get_convention

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    TipGuideError, NoGuidesError, FollowerError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    UpGuideError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingRootError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_decorators import unlock

from .pymel_limb_attributes import AttributesEnum as ae, AttributesEnum
from ...connections import unlocked_connect_attr


class PymelLimb(pymel_tools.CustomPymelJoint):
    """
    Pymel Virtual Instance that stores every important data necessary during
    the guiding and building process of any limb.
    Also stores the Graph 2d direction and position of the Limb for picker
    representation.
    """
    # PymelLim specific
    _jointClassID = 'pymel_limb'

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
        for _ in ae.SHORT_ATTRIBUTES:
            if _ == ae.SEGMENTS:
                new_node.addAttr(_, attributeType='short',
                                 hasMinValue=True, minValue=1)
            else:
                new_node.addAttr(_, attributeType='short')
            new_node.setAttr(_, lock=True)
        for _ in ae.BOOL_ATTRIBUTES:
            new_node.addAttr(_, attributeType='bool', dv=False)
            new_node.setAttr(_, lock=True)
        for _ in ae.STRING_ATTRIBUTES:
            new_node.addAttr(_, dataType="string")
        for _ in ae.DOUBLE2_ATTRIBUTES:
            attribute_type = 'double2'
            new_node.addAttr(_, at=attribute_type)
            new_node.addAttr(f'{_}_x', at=attribute_type[:-1], parent=_)
            new_node.addAttr(f'{_}_y', at=attribute_type[:-1], parent=_)
        for _ in ae.SHORT3_ATTRIBUTES:
            attribute_type = 'short3'
            new_node.addAttr(_, at=attribute_type)
            new_node.addAttr(f'{_}_x', at=attribute_type[:-1], parent=_)
            new_node.addAttr(f'{_}_y', at=attribute_type[:-1], parent=_)
            new_node.addAttr(f'{_}_z', at=attribute_type[:-1], parent=_)
        for _ in ae.DOUBLE_ATTRIBUTES:
            attribute_type = 'double'
            new_node.addAttr(_, attributeType=attribute_type)
        for _ in ae.DOUBLE3_ATTRIBUTES:
            attribute_type = 'double3'
            new_node.addAttr(_, at=attribute_type)
            new_node.addAttr(f'{_}_x', at=attribute_type[:-1], parent=_)
            new_node.addAttr(f'{_}_y', at=attribute_type[:-1], parent=_)
            new_node.addAttr(f'{_}_z', at=attribute_type[:-1], parent=_)
        for _ in ae.MULTI_ATTRIBUTES:
            new_node.addAttr(_, multi=True)
        # pm.lockNode(new_node, lock=True)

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
    def naming_convention(self):
        return get_convention(self.naming_convention_name.get())

    @property
    def label(self):
        # core_name = self.naming_convention.get_core_name(self.nodeName())
        core_name = self.otherType.get()
        increment = str(self.increment.get()) if self.increment.get() else ''

        return f'{core_name}{increment}'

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
        return pm.Attribute(f'{node}.{attribute_name}')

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

    def get_tip_joint(self):
        tip_joints = self.get_connected_elements(ae.TIP_JOINT)
        if len(tip_joints) != 1:
            raise IndexError(f'Expected only one tip_joint for pymel_limb: '
                             f'{self}, got {tip_joints}.')
        return tip_joints[0]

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

    def set_maya_joint_type_label(self, new_type):
        """
        Synchronize maya joint type label built in attribute's value with
        given new limb_type and update otherType attribute if given new_type
        does not exist in the built in enum list and get_joint_type_index
        function returns index 18.
        :param new_type: Pymonk limb type (in lower snake case).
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
        new_args = list(args)
        new_args.insert(0, self)
        LOGGER.debug(f'args: {args}')
        LOGGER.debug(f'new_args: {new_args}')
        try:
            return add_attr(*new_args, **kwargs)
        except AttributeNameError as e:
            raise e

    @unlock
    def connect_attr(self, source_attr, destination_attr, lock_source=False,
                     lock_destination=False):
        """
        Unlock PymelLimb and connect given source_attr to given destination
        attr.
        :param source_attr:
        :type source_attr:
        :param destination_attr:
        :type destination_attr:
        :return:
        :rtype:
        """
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
        pm.connectAttr(source_attr, destination_attr, lock=False)

        for attr, lock_node, lock_attr in zip(attrs, lock_nodes, lock_attrs):
            node = attr.node()
            if lock_node:
                pm.lockNode(node, lock=True)
            if lock_attr:
                attr.set(lock=True)

    @unlock
    def setParent(self, *args, **kwargs):
        super(PymelLimb, self).setParent(*args, **kwargs)

    @unlock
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
        LOGGER.debug(f'Adding {PymonkEnum.ASSET_NAME} string attribute to self'
                     f' {self}...')
        self.add_attr('string', PymonkEnum.ASSET_NAME)
        # self.addAttr(PymonkEnum.ASSET_NAME, dataType="string")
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
        new_name = self.naming_convention.get_name(core_name=self.label,
                                                   item_type='limb',
                                                   side=self.get_side_name(),
                                                   extra_part='')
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

    @unlock
    def set_parent(self, new_parent):
        LOGGER.info(f'Parenting {self} to new_parent {new_parent}...')
        self.setParent(new_parent)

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
        return self.root.get_connected_element(ae.GUIDES_GRP)

    def get_guide_joints_grp(self):
        """
        root only
        :return: single maya node connected to the guides_grp attribute
        :rtype: Pymel Maya Node
        """
        return self.root.get_connected_element(ae.GUIDE_JOINTS_GRP)

    def get_guide_helpers_grp(self):
        """
        root only
        :return: single maya node connected to the guides_grp attribute
        :rtype: Pymel Maya Node
        """
        return self.root.get_connected_element(ae.GUIDE_HELPERS_GRP)

    def get_guides(self):
        return self.get_connected_elements(ae.GUIDES)

    def get_guides_for_placement(self):
        """
        Return guides in a specific order for placement accuracy (base needs
        to be placed first, then tip, then up, so that split guide can
        finally be placed on the proper plane).
        :return: list containing base_guide, tip_guide, up_guide and
        split_guides if any.
        :rtype: list
        """
        return [self.get_base_guide(), self.get_tip_guide(),
                self.get_up_guide()] + self.get_split_guides()

    def get_guide_joints(self):
        return self.get_connected_elements(ae.GUIDE_JOINTS)

    def get_followers(self):
        return self.get_connected_elements(ae.FOLLOWERS)

    def is_follower(self, potential_follower):
        try:
            if potential_follower in self.get_followers():
                LOGGER.debug(f'Limb {potential_follower} is a '
                             f'follower of pymel_limb {self}.')
                return True
            return False
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.debug(str(e))
            return False

    def get_edge_color(self, parent_pymel_limb):
        edge_color = PymonkEnum.GREY
        if self.is_follower(parent_pymel_limb):
            edge_color = PymonkEnum.YELLOW
        LOGGER.debug(f'Returning {edge_color}')
        return edge_color

    def get_leader(self):
        try:
            attribute = self.get_attribute(ae.FOLLOWER_PLUG)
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
        try:
            return self.get_guides()[0]
        except IndexError:
            raise NoGuidesError(f'{self} has no guide built yet.')

    def get_split_guides(self):
        return self.get_guides()[1:-2]

    def get_split_guide_joints(self):
        return self.get_guide_joints()[1:]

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
        return self.get_connected_elements(ae.FOLLOWER_GUIDES)

    def get_system_nodes(self):
        return self.get_connected_elements(ae.SYSTEM_NODES)

    def get_guide_system_nodes(self):
        return self.get_connected_elements(ae.GUIDE_SYSTEM_NODES)

    def get_anims(self):
        controllers = []
        for _ in ae.ALL_ANIMS:
            try:
                controllers.extend(self.get_connected_elements(_))
            except pm.MayaAttributeError:
                continue
        return controllers

    def get_controllers_mirror(self):
        return self.get_connected_elements(ae.CONTROLLERS_MIRROR)

    def get_skin_joints(self):
        return self.get_connected_elements(ae.SKIN_JOINTS)

    def get_skin_joints_mirror(self):
        return self.get_connected_elements(ae.SKIN_JOINTS_MIRROR)

    def get_fk_joints(self):
        return self.get_connected_elements(ae.FK_JOINTS)

    def get_fk_anims(self):
        return self.get_connected_elements(ae.FK_ANIMS)

    def get_fk_controllers_mirror(self):
        return self.get_connected_elements(ae.CONTROLLERS_MIRROR_FK)

    def get_ik_joints_mirror(self):
        return self.get_connected_elements(ae.IK_JOINTS_MIRROR)

    def get_ik_joints(self):
        return self.get_connected_elements(ae.IK_JOINTS)

    def get_ik_anims(self):
        return self.get_connected_elements(ae.IK_ANIMS)

    def get_ik_root_null(self):
        elements = self.get_connected_elements(ae.IK_ROOT_NULL)
        amount = len(elements)
        if amount > 1:
            raise IndexError(f'Expected a single ik_root_null, got {amount}')
        return elements[0]

    def get_ik_offset_null(self):
        elements = self.get_connected_elements(ae.IK_OFFSET_NULL)
        amount = len(elements)
        if amount > 1:
            raise IndexError(f'Expected a single ik_offset_null, got {amount}')
        return elements[0]

    def get_ik_handles(self):
        return self.get_connected_elements(ae.IK_HANDLES)

    def get_ik_handle_null(self):
        return self.get_connected_elements(ae.IK_HANDLE_NULL)

    def get_ik_controllers_mirror(self):
        return self.get_connected_elements(ae.CONTROLLERS_MIRROR_IK)

    def get_system_nodes_mirror(self):
        return self.get_connected_elements(ae.SYSTEM_NODES_MIRROR)

    def get_ik_snap(self):
        return self.get_connected_elements(ae.IK_SNAP)

    def get_ik_snap_mirror(self):
        return self.get_connected_elements(ae.IK_SNAP_MIRROR)

    def get_ik(self):
        return self.get_connected_elements(ae.IK)

    def get_fk(self):
        return self.get_connected_elements(ae.FK)

    def get_fk_mirror(self):
        return self.get_connected_elements(ae.FK_MIRROR)

    def get_ik_mirror(self):
        return self.get_connected_elements(ae.IK_MIRROR)

    def get_best_fk_anim_parent(self):
        """
        :return: children_plug null if any, or the last fk controller.
        :rtype: pm.nt.Transform
        """
        try:
            return self.get_connected_element(ae.CHILDREN_ANIMS_ANCHOR)
        except (pm.MayaAttributeError, ConnectionError):
            return self.get_fk_anims()[-1]

    def get_best_ik_anim_parent(self):
        """
        :return: children_plug null if any, or the last fk controller.
        :rtype: pm.nt.Transform
        """
        return self.get_ik_anims()[-1]
        # try:
        #     # return self.get_connected_element(ae.CHILDREN_CONTROLLERS_ANCHOR)
        # except (pm.MayaAttributeError, ConnectionError):
        #     return self.get_ik_controllers()[-1]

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

    def reset_multi_attributes(self):
        for attr in self.get_multi_attributes():
            self.reset_multi_attr(attr)

    @staticmethod
    def get_guides_delete_attributes():
        return ae.GUIDES_DELETE_ATTRIBUTES

    @staticmethod
    def get_mod_delete_attributes():
        return ae.MOD_DELETE_ATTRIBUTES

    @staticmethod
    def get_rig_delete_attributes():
        return ae.RIG_DELETE_ATTRIBUTES

    def delete_attr(self, attr):
        """
        delete given attribute
        :param attr: attribute name
        :type attr: str
        """
        attribute = pm.Attribute(f'{self}.{attr}')
        system_grp = self.root.get_connected_element(ae.SYSTEM_GRP)
        if pm.objExists(attribute):
            connected_elements = self.get_connected_elements(attr)
            if connected_elements:
                connected_node = connected_elements[-1]
                children = pm.listRelatives(connected_node)
                for child in children:
                    if pm.hasAttr(child, ae.LIMB_PART_TYPE):
                        connections = pm.listConnections(
                                f'{child}.{ae.LIMB_PART_TYPE}',
                                s=True)
                        if connections:
                            child_limb = connections[0]
                            if child_limb != self:
                                pm.parent(child, w=True)

            if pm.getAttr(attribute, mi=True) is not None:
                for i, multi_indice in enumerate(
                        pm.getAttr(attribute, multiIndices=True)):
                    connections = pm.listConnections(attribute[i])
                    if connections:
                        connected_nodes = pm.listConnections(connections)
                        if isinstance(connected_nodes, (list, tuple)):
                            if system_grp in connected_nodes:
                                connected_nodes.pop(
                                    connected_nodes.index(system_grp))
                                pm.delete(connected_nodes)
                            elif connected_nodes == system_grp:
                                continue

            self.deleteAttr(attr)

    @unlock
    def reset_multi_attr(self, node_type):
        """
        reset an attribute from a limb loc. Deletes all the connections and
        reset the list
        :param node_type: string
        """
        attribute_name = node_type
        LOGGER.debug(f'Deleting {self.name()}.{attribute_name}...')
        self.delete_attr(attribute_name)
        self.add_attr('multi', attribute_name)
        # self.addAttr(attribute_name, multi=True)

    def delete_limb_elements(self, attribute_name):
        """
        Delete limb elements connected to an attribute with given attribute_name
        :param attribute_name: name of the attribute to delete connections from
        :type attribute_name: str
        """
        full_attribute_name = f'{self}.{attribute_name}'
        LOGGER.info(f'Deleting limb_elements from {full_attribute_name}...')
        attribute = pm.Attribute(f'{full_attribute_name}')
        LOGGER.info(f'attribute: {attribute}')
        is_multi = pm.addAttr(attribute, q=True, multi=True)
        LOGGER.info(f'is_multi: {is_multi}')
        if not is_multi:
            raise AttributeError(f'Only attributes of type multi should be '
                                 f'deleted. {attribute} should be skipped.')
        elements = self.get_connected_elements(attribute_name)
        LOGGER.info(f'Deleting {len(elements)} limb_elements from '
                    f'{self}.{attribute_name} '
                    f'({pm.getAttr(attribute, type=True)})...')
        for element in elements:
            LOGGER.info(f'{SPACE}- {element}')
        elements_amount = len(elements)
        pm.delete(elements)
        LOGGER.info(f'Resetting multi_attr {full_attribute_name}...')
        self.reset_multi_attr(attribute_name)
        return elements_amount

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
            self.add_attr('multi', ln=attribute_name)
            # self.addAttr(attribute_name, multi=multi)
        else:
            self.add_attr('bool', ln=attribute_name)
            # self.addAttr(attribute_name, at='bool')
        return self.get_attribute(attribute_name)

    def _connect_element(
            self, element, attribute_name,
            element_plug_attribute_name=ae.LIMB_PART_TYPE,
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
        ind = Indent(0)
        LOGGER.debug('Connecting element...')
        LOGGER.debug(f'{ind.nt(1)}element: {element}')
        LOGGER.debug(f'{ind.nt(1)}attribute_name: {attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}element_plug_attribute_name: '
                     f'{element_plug_attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}multi: {multi}')

        index = None
        try:
            pymel_attr = self.get_attribute(attribute_name)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Trying to get index from '
                             f'attribute_name...')
                LOGGER.debug(f'pymel_attr.get(): {pymel_attr.get()}')
                index = len(pymel_attr.get())
        except pm.MayaAttributeError as e:
            LOGGER.warning(str(e))

            pymel_attr = self.add_attribute(attribute_name, multi=multi)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Setting index to default 0.')
                index = 0
        LOGGER.debug(f'{ind.nt(2)}index: {index}')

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
            if isinstance(element, PymelLimb):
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

        is_multi = pm.addAttr(pymel_attr, q=True, multi=True)
        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            if not is_multi:
                raise AttributeError(f'Cannot connect {pymel_attr} >'
                                     f' {element_plug_attribute}.\n'
                                     f'({pymel_attr} is non-multi)')
            # pm.connectAttr(pymel_attr[index], element_plug_attribute)
            self.connect_attr(pymel_attr[index], element_plug_attribute,
                              lock_destination=True)
            # element_plug_attribute.set(lock=True)
        else:
            if is_multi:
                raise AttributeError(f'Cannot connect {pymel_attr} >'
                                     f' {element_plug_attribute}.\n'
                                     f'({pymel_attr} is multi)')
            self.connect_attr(pymel_attr, element_plug_attribute)
            # unlocked_connect_attr(pymel_attr, element_plug_attribute)

    def connect_multi_element(
            self, element, attribute_name,
            element_plug_attribute_name=ae.LIMB_PART_TYPE
    ):
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=True)

    def connect_single_element(
            self, element, attribute_name,
            element_plug_attribute_name=ae.LIMB_PART_LABEL):
        self._connect_element(element, attribute_name,
                              element_plug_attribute_name, multi=False)

    @unlock
    def add_follower(self, follower):
        if not isinstance(follower, PymelLimb):
            raise TypeError(f'Expected a follower of type {PymelLimb}, '
                            f'got {follower} ({type(follower)}).')
        follower_attribute_name = ae.FOLLOWERS
        try:
            self.get_attribute(follower_attribute_name)
        except pm.MayaAttributeError:
            self.add_attr('multi', follower_attribute_name)
            # self.add_attr(multi, follower_attribute_name)
            # self.addAttr(follower_attribute_name, multi=True)
        if self.is_follower(follower):
            raise FollowerError(f'Limb {follower} is already a follower of '
                                f'{self}.')
        if follower.is_follower(self):
            raise FollowerError(f'Limb {self} is already a follower of '
                                f'{follower}.')
        LOGGER.info(f'Adding follower {follower} to {self}')
        self.connect_multi_element(
            follower, follower_attribute_name,
            element_plug_attribute_name=ae.FOLLOWER_PLUG)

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
        if attribute_name == ae.SIDE:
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

    def get_limb_settings(self):
        limb_settings_dict = {}
        for attr_name in ae.LIMB_SETTINGS:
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
        Symmetries sided values based on given pymel_limb
        :param pymel_limb:
        :type pymel_limb:
        :return:
        :rtype:
        """
        ind = Indent(0)
        LOGGER.info(f'{ind.nt()}Symmetrising self {self} from {pymel_limb}...')
        for attr in AttributesEnum.SYMMETRIC_ATTRIBUTES:
            LOGGER.info(f'{ind.nt(1)}mirroring attribute {attr}...')
            source_attr = pymel_limb.get_attribute(attr)
            LOGGER.info(f'{ind.nt(1)}source_attr: {source_attr}...')
            source_value = source_attr.get()
            LOGGER.info(f'{ind.nt(1)}source_value: {source_value}...')
            destination_value = [
                a * b for a, b in zip(source_value, mirror_vector)]
            LOGGER.info(f'{ind.nt(1)}destination_value: {destination_value}...')
            self.set_locked_attribute(attr, destination_value)

        for attr in AttributesEnum.SIGNED_ATTRIBUTES:
            LOGGER.info(f'{ind.nt(1)}mirroring attribute {attr}...')
            source_attr = pymel_limb.get_attribute(attr)
            LOGGER.info(f'{ind.nt(1)}source_attr: {source_attr}...')
            source_value = source_attr.get()
            LOGGER.info(f'{ind.nt(1)}source_value: {source_value}...')
            destination_value = [-1 * a for a in source_value]
            LOGGER.info(f'{ind.nt(1)}destination_value: {destination_value}...')
            self.set_locked_attribute(attr, destination_value)


virtualClasses.register(PymelLimb, nameRequired=False)
