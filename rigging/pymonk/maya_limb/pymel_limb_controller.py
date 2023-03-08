import pymel.core as pm

from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, SPACE

from smks_core.rigging.pymonk.maya_limb.pymel_limb import PymelLimb
from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum

from ..limb_settings import LimbSettings
from .builders.guide_builder import GuideBuilder
from .pymel_limb_attributes import AttributesEnum


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to dealing with
    PymelLimbs
    """

    def __init__(self):
        object.__init__(self)

    # Properties
    @property
    def limb_graph_info_attributes(self):
        """
        Return a list of attributes that should be displayed aside from the
        graph view
        :return: list of attribute names
        :rtype: list
        """
        return PymelLimb.GRAPH_INFO

    # Check methods
    @staticmethod
    def check_pymel_limb(item):
        """
        Raise a TypeError if given item is not a PymelLimb instance
        :param item: any item
        :type item: any type
        :raise TypeError: if given item is not a PymelLimb instance
        """
        if not isinstance(item, PymelLimb):
            raise TypeError('Expected PymelLimb instance, got {}'.format(
                type(item)))

    @staticmethod
    def get_new_or_existing_pymel_limb(pymel_limb_name):
        return pymel_tools.get_virtual_instance_from_name(
            pymel_limb_name, PymelLimb)

    # Get methods
    @staticmethod
    def get_pymel_limbs():
        """
        List all existing instances of PymelLimb in the scene.
        :return: All instances of PymelLimb in the scene.
        :rtype: list
        """
        return pymel_tools.list_virtual_instances(PymelLimb)

    @classmethod
    def get_pymel_limb_from_element(cls, element):
        connections = pm.listConnections(
            f'{element}.{AttributesEnum.LIMB_PART_TYPE}', d=False, s=True)
        for pymel_limb in cls.get_pymel_limbs():
            if pymel_limb in connections:
                return pymel_limb

    @classmethod
    def get_pymel_limbs_of_type(cls, limb_type, side=None, increment=None):
        """
        Return a list of PymelLimb instances with the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :param side: limb side name
        :type side: str, unicode
        :param increment: limb increment (when more than on of the same type)
        :type increment: int
        :return: list of PymelLimb instances
        :rtype: list
        """
        LOGGER.debug('limb_type: {}'.format(limb_type))
        LOGGER.debug('side: {}'.format(side))
        LOGGER.debug('increment: {}'.format(increment))
        pymel_limbs_of_type = set()
        for pymel_limb in cls.get_pymel_limbs():
            pymel_limb_type = pymel_limb.otherType.get()
            if pymel_limb_type == limb_type:
                if side is None and increment is None:
                    # pymel limb matches specified type
                    pymel_limbs_of_type.add(pymel_limb)
                else:
                    pymel_side_name = pymel_limb.get_side_name()
                    pymel_increment = pymel_limb.increment.get()
                    if side and pymel_side_name == side:
                        # pymel limb matches specified type and side
                        pymel_limbs_of_type.add(pymel_limb)
                    if increment and pymel_increment == increment:
                        # pymel limb matches specified type and increment
                        pymel_limbs_of_type.add(pymel_limb)
        return list(pymel_limbs_of_type)

    @classmethod
    def get_pymel_limb_from_name(cls, name):
        """
        Return a pymel_limb instance that has the given name
        :param name: name that the sought pymel_limb should have
        :type name: str
        :return: PymelLimb instance with given name
        :rtype: PymelLimb
        """
        pymel_limbs = cls.get_pymel_limbs()
        for pymel_limb in pymel_limbs:
            if pymel_limb.name() == name:
                return pymel_limb

    @classmethod
    def get_selected_pymel_limbs(cls):
        """
        Return a list of selected pymel_limbs
        :return: selected pymel_limbs
        :rtype: list
        """
        pymel_limbs = cls.get_pymel_limbs()
        return pm.ls(pymel_limbs, sl=True)

    @classmethod
    def get_selected_pymel_limbs_of_type(cls, limb_type):
        """
        Return a list of selected pymel_limbs with specific limb_type
        :param limb_type: specific desired limb_type name
        :rtype limb_type: str
        :return: selected pymel_limbs
        :rtype: list
        """
        type_specific_pymel_limbs = cls.get_pymel_limbs_of_type(limb_type)
        return pm.ls(type_specific_pymel_limbs, sl=True)

    @staticmethod
    def parent_limb(pymel_limb, new_parent_pymel_limb):
        pm.parent(pymel_limb, new_parent_pymel_limb)

    # Selection methods
    @staticmethod
    def set_limb_graph_position(limb_loc, graph_position):
        """
        Set the limb_loc.graph_position attribute to given x,y coordinates
        :param limb_loc:
        :type limb_loc:
        :param graph_position:
        :type graph_position:
        """
        LOGGER.debug('Setting graph_position {} to limb_loc {}...'.format(
            graph_position, limb_loc))
        limb_loc.graph_position.set(graph_position)

    # @classmethod
    # def get_limb_name(cls, limb_loc):
    #     # cls.check_pymel_limb(limb_loc)
    #     return limb_loc.nodeName().capitalize()

    @staticmethod
    def select_maya_limb(pymel_limbs):
        """
        Select given pymel_limb in Maya Scene
        :param pymel_limbs: list of pymel_limbs
        :type pymel_limbs: list
        """
        pm.select(pymel_limbs, replace=True)

    # Guides methods
    @staticmethod
    def create_limb_guides(pymel_limb):
        """
        Create given pymel_limb's guides
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        """
        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.create()
        guide_builder.post_create()
        guide_builder.set_maya_to_guide_mode()

    # Mod methods
    @staticmethod
    def create_limb_mod(pymel_limb):
        """
        Get the appropriate builder to build specific geometries necessary
        for given pymel limb
        :param pymel_limb: pymel_limb to build geometry for
        :type pymel_limb: PymelLimb
        """
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)

        # Create an instance of ModBuilder
        mod_builders = limb_settings.get_mod_builders(pymel_limb)
        LOGGER.info('mod_builders: {}'.format(mod_builders))

        # Ask the guide_builder to create the rig
        for builder in mod_builders:
            builder.create()

    # Rig methods
    @staticmethod
    def create_limb_rig(pymel_limb):
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)

        # Create an instance of ModBuilder
        # mod_builders = limb_settings.get_mod_builders(pymel_limb)
        # LOGGER.info('mod_builders: {}'.format(mod_builders))

        # Ask the guide_builder to create the rig
        # for builder in mod_builders:
        #     builder.create()

        # Create an instance of RigBuilder
        rig_builders = limb_settings.get_rig_builders(pymel_limb)
        LOGGER.info('rig_builders: {}'.format(rig_builders))

        # Ask the guide_builder to create the rig
        for builder in rig_builders:
            builder.create()

    # Delete methods
    @staticmethod
    def delete_limb(pymel_limb):
        """
        Delete given pymel limb
        :param pymel_limb:
        :type pymel_limb:
        """
        LOGGER.info('pymel_limb: {}'.format(pymel_limb))
        pm.select(clear=True)
        pm.delete(pymel_limb)

    @staticmethod
    def delete_nodes(pymel_limb, node_type):
        """
        delete all the nodes of a certain category linked to this pymel_limb
        :param node_type: string
        """
        nodes = pymel_limb.get_pymel_limb_connections(node_type)
        if not nodes:
            raise AttributeError('No node seem to be connected to {}.{}'.format(
                pymel_limb, node_type))
        for node in nodes:
            try:
                pm.delete(node)
            except Exception as e:
                raise e

    @classmethod
    def delete_limb_guides(cls, pymel_limb):
        """
        Delete all the guide elements of the given pymel limb and reset all its
        guides attributes
        """
        children_pymel_limbs = pymel_limb.get_children(ad=False)
        guides_grp = pymel_limb.get_guides_grp()

        # un-parent every child to avoid them being deleted
        for child in children_pymel_limbs:
            LOGGER.info('Getting base guide from {}...'.format(child))
            try:
                child_base_guide = child.get_base_guide()
                pm.parent(child_base_guide, guides_grp)
            except IndexError as e:
                LOGGER.warning(str(e))

        matrix = pm.xform(pymel_limb, q=True, ws=True, m=True)

        # follower_limbs = pymel_limb.get_followers()
        # for limb in follower_limbs:
        #     tip_guide = limb.get_tip_guide()
        #     matrix = pm.xform(tip_guide, q=True, ws=True, m=True)

        # for attribute_name in (
        #         AttributesEnum.GUIDES_GRP,
        #         AttributesEnum.GUIDES,
        #         AttributesEnum.GUIDE_HELPERS_GRP,
        #         AttributesEnum.GUIDE_JOINTS,
        #         AttributesEnum.GUIDE_CONTROLLERS,
        #         AttributesEnum.GUIDE_SYSTEM_NODES
        # ):
        for attribute_name in pymel_limb.get_multi_attributes():
            try:
                pymel_limb.delete_limb_elements(attribute_name)
            except pm.MayaAttributeError as e:
                LOGGER.warning(str(e))
        pm.xform(pymel_limb, ws=True, m=matrix)

    @staticmethod
    def delete_limb_rig(pymel_limb):
        if pymel_limb.otherType.get() == PymonkEnum.ROOT:
            rig_grp = pymel_limb.get_system_nodes()[0]
            pm.delete(rig_grp)

        for attr in pymel_limb.get_multi_attributes():
            pymel_limb.reset_multi_attr(attr)
        # pymel_limb.reset_multi_attr(AttributesEnum.SKIN_JOINTS)
        # pymel_limb.reset_multi_attr(AttributesEnum.CONTROLLERS)
        # pymel_limb.reset_multi_attr(AttributesEnum.SYSTEM_NODES)
        #
        # pymel_limb.delete_attr(AttributesEnum.CONTROLLERS_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.CONTROLLERS_IK)
        # pymel_limb.delete_attr(AttributesEnum.CONTROLLERS_MIRROR_IK)
        # pymel_limb.delete_attr(AttributesEnum.CONTROLLERS_FK)
        # pymel_limb.delete_attr(AttributesEnum.CONTROLLERS_MIRROR_FK)
        # pymel_limb.delete_attr(AttributesEnum.SKIN_JOINTS_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.SYSTEM_NODES_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.IK)
        # pymel_limb.delete_attr(AttributesEnum.IK_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.FK)
        # pymel_limb.delete_attr(AttributesEnum.FK_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.IK_SNAP)
        # pymel_limb.delete_attr(AttributesEnum.IK_SNAP_MIRROR)
        # pymel_limb.delete_attr(AttributesEnum.IK_JOINTS)
        # pymel_limb.delete_attr(AttributesEnum.IK_JOINTS_MIRROR)


