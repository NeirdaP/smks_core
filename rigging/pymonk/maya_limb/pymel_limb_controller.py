import pymel.core as pm

from smks_core.utils.maya import pymel_tools
from smks_core.logging import LOGGER, Indent

from supa.lib.py_tools.features.pymonk.view.dialogs.confirm_dialog import \
    ConfirmDialog

from smks_core.rigging.pymonk.maya_limb.pymel_limb import PymelLimb
from smks_core.utils.maya.xforms import get_local_normalized_vector, \
    get_distance_between_items
from smks_core.utils.python.math_tools import is_close
from .pymel_limb_exceptions import NoGuidesError, ExistingModError, \
    NotDeletedError

from ..limb_settings import LimbSettings
from .pymel_limb_attributes import AttributesEnum


class PymelLimbController(object):
    """
    Holds every attribute, method and property relative to dealing with
    PymelLimbs
    """

    def __init__(self):
        object.__init__(self)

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
        LOGGER.info(f'Getting new or existing pymel_limb from name'
                    f' {pymel_limb_name}...')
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
        """
        Return the PymelLimb connected to limbpart_type attribute of given item.
        :param element: item to get connections from.
        :type element: pm.nt.Transform, pm.nt.Joint
        :return: related PymelLimb
        :rtype: PymelLimb
        """
        connections = pm.listConnections(
            f'{element}.{AttributesEnum.LIMB_PART_TYPE}', d=False, s=True)
        for pymel_limb in cls.get_pymel_limbs():
            if pymel_limb in connections:
                return pymel_limb

    def recursive_get_depth(self, pymel_limb):
        """
        Recursive function that loops onto itself to ask every limb and all
        of their children to return their depth
        """
        children = pymel_limb.get_children()
        if not children:
            return 1
        else:
            depths = [self.recursive_get_depth(child) for child in children]
            return max(depths) + 1

    @classmethod
    def get_pymel_limbs_of_type(cls, limb_type, side=None, increment=None):
        """
        Return a list of PymelLimb instances with the given limb_type
        :param limb_type: limb_type
        :type limb_type: str, unicode
        :param side: limb side name
        :type side: str, unicode
        :param increment: limb increment (when more than one of the same type)
        :type increment: int, None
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
                    if all([side,
                            increment,
                            pymel_side_name == side,
                           pymel_increment == increment]):
                        pymel_limbs_of_type.add(pymel_limb)
                    elif all([side,
                              not increment,
                              pymel_side_name == side]):
                        # pymel limb matches specified type and side
                        pymel_limbs_of_type.add(pymel_limb)
                    elif all([not side,
                              increment,
                              pymel_increment == increment]):
                        # pymel limb matches specified type and increment
                        pymel_limbs_of_type.add(pymel_limb)

        return list(pymel_limbs_of_type)

    @staticmethod
    def sort_pymel_limbs_with_global_index(pymel_limbs):
        """
        Return a sorted list of given pymel_limbs based on their ascending
        global_index
        :param pymel_limbs: list of PymelLimbs to sort
        :type pymel_limbs: list
        :return: sorted list of PymelLimbs based on their ascending global index
        :rtype: list
        """
        return sorted(pymel_limbs, key=lambda x: x.global_index.get())
        # ind = Indent(0)
        # index_sorted_pymel_limbs = sorted(
        #     pymel_limbs, key=lambda x: x.global_index.get())
        # LOGGER.info('index_sorted_pymel_limbs:')
        # for _ in index_sorted_pymel_limbs:
        #     LOGGER.info(f'{ind.nt(1)}- [{_.global_index.get()}] {_}')
        # return index_sorted_pymel_limbs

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

    # @classmethod
    # def get_selected_pymel_limbs(cls):
    #     """
    #     Return a list of selected pymel_limbs
    #     :return: selected pymel_limbs
    #     :rtype: list
    #     """
    #     pymel_limbs = cls.get_pymel_limbs()
    #     return pm.ls(pymel_limbs, sl=True)

    # @classmethod
    # def get_selected_pymel_limbs_of_type(cls, limb_type):
    #     """
    #     Return a list of selected pymel_limbs with specific limb_type
    #     :param limb_type: specific desired limb_type name
    #     :rtype limb_type: str
    #     :return: selected pymel_limbs
    #     :rtype: list
    #     """
    #     type_specific_pymel_limbs = cls.get_pymel_limbs_of_type(limb_type)
    #     return pm.ls(type_specific_pymel_limbs, sl=True)

    @staticmethod
    def parent_limb(pymel_limb, new_parent_pymel_limb):
        pm.parent(pymel_limb, new_parent_pymel_limb)

    # Selection methods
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
    def build_limb_guides(pymel_limb):
        """
        Create given pymel_limb's guides
        :param pymel_limb: PymelLimb instance
        :type pymel_limb: PymelLimb
        """
        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.build()
        guide_builder.post_create()

    @staticmethod
    def get_pymel_limb_from_guide(guide):
        pymel_limbs = [
            connection.node() for connection in pm.listConnections(
                f'{guide}.{AttributesEnum.LIMB_PART_TYPE}', p=True)
            if AttributesEnum.GUIDES in connection.attrName()]

        if len(pymel_limbs) > 1:
            raise IndexError(f'More than one PymelLimb has been found '
                             f'connected to guide {guide}')
        return pymel_limbs[0]

    @classmethod
    def lock_limb_guide(cls, limb_guide):
        """
        Create given pymel_limb's guides
        :param limb_guide: limb_guide
        :type limb_guide: pm.nt.Transform
        """
        pymel_limb = cls.get_pymel_limb_from_guide(limb_guide)

        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.lock_guide(limb_guide)

    @classmethod
    def unlock_limb_guide(cls, limb_guide):
        """
        Create given pymel_limb's guides
        :param limb_guide: limb_guide
        :type limb_guide: pm.nt.Transform
        """
        pymel_limb = cls.get_pymel_limb_from_guide(limb_guide)

        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)

        # Ask the guide_builder to create the guides
        guide_builder.unlock_guide(limb_guide)

    # Mod methods
    @staticmethod
    def build_limb_mod(pymel_limb):
        """
        Get the appropriate builder to build specific geometries necessary
        for given pymel limb
        :param pymel_limb: pymel_limb to build geometry for
        :type pymel_limb: PymelLimb
        """
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)

        # Create an instance of ModBuilder
        mod_builders = limb_settings.get_mod_builders(pymel_limb)
        LOGGER.debug(f'{pymel_limb} mod_builders: {mod_builders}')

        # Ask the guide_builder to create the rig
        for builder in mod_builders:
            builder.build()

    # Rig methods
    @staticmethod
    def build_limb_rig(pymel_limb):
        """
        Get limb_Settings from given PymelLimb and get a RigBuilder from it.
        Then ask the RigBuilder to create the rig.
        :param pymel_limb: PymelLimb to build
        :type pymel_limb: PymelLimb
        """
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        for rig_builder in limb_settings.get_rig_builders(pymel_limb):
            LOGGER.debug(f'rig_builder: {rig_builder}')
            rig_builder.build()

    # Delete methods
    @staticmethod
    def delete_limb(pymel_limb):
        """
        Unlock, then delete given pymel limb.
        :param pymel_limb:
        :type pymel_limb:
        """
        LOGGER.info('Deleting pymel_limb: {}'.format(pymel_limb))
        pm.select(clear=True)
        pm.lockNode(pymel_limb, lock=False)
        pm.delete(pymel_limb)
        if pm.objExists(pymel_limb):
            pm.lockNode(pymel_limb, lock=True)
            raise NotDeletedError(f' Cannot delete \'{pymel_limb}\' as it has '
                                  'locked or read-only children.')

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

    @staticmethod
    def _check_item_matrix(item, ref_matrix):
        """
        Compare given item's matrix and compare it to given ref_matrix,
        then raise a ValueError if they are not identical.
        :param item: Maya item transform
        :type item: pm.nt.Transform, pm.nt.Joint, PymelLimb
        :param ref_matrix: reference matrix
        :type ref_matrix: tuple, list
        :raise ValueError: if item's matrix is not identical to ref_matrix
        """
        current_matrix = pm.xform(item, q=True, ws=True, m=True)
        LOGGER.debug(f'new_matrix: {current_matrix}')
        mismatching_values = []
        if len(current_matrix) != len(ref_matrix):
            raise RuntimeError(f'Expected matrices of size 16, got '
                               f'{len(current_matrix)}, {len(ref_matrix)}.')
        for current, ref in zip(current_matrix, ref_matrix):
            if not is_close(current, ref):
                LOGGER.warning(f'mismatching value: {current} != {ref}')
                mismatching_values.append((current, ref))
        if mismatching_values:
            raise ValueError(f'Expected matrix:\n{ref_matrix}\ngot:\n'
                             f'{current_matrix}.')

    @staticmethod
    def unparent_child_limbs(pymel_limb):
        """
        un-parent every child to prevent them from being deleted
        :return:
        :rtype:
        """
        ind = Indent(0)
        LOGGER.debug(f'{ind.nt()}Unparenting children limbs from pymel_limb'
                    f' {pymel_limb}...')
        children_pymel_limbs = pymel_limb.get_children(ad=False)
        guides_grp = pymel_limb.get_guides_grp()
        for child in children_pymel_limbs:
            LOGGER.debug('Getting base guide from {}...'.format(child))
            try:
                child_base_guide = child.get_base_guide()
                pm.parent(child_base_guide, guides_grp)
            except NoGuidesError as e:
                LOGGER.warning(str(e))
        LOGGER.debug(f'{ind.nt()}Unparenting children limbs from pymel_limb'
                    f' {pymel_limb} done.')

    @staticmethod
    def store_limb_directions(pymel_limb):
        """
        Calculate current direction and up_direction normalized vectors and
        store them in their respective PymelLimb attributes
        :param pymel_limb: pymel_limb
        :type pymel_limb: PymelLimb
        """
        if not isinstance(pymel_limb, PymelLimb):
            raise TypeError(f'Expected a PymelLimb, got {pymel_limb} (type: '
                            f'{type(pymel_limb)})')
        base_guide = pymel_limb.get_base_guide()
        tip_guide = pymel_limb.get_tip_guide()
        up_guide = pymel_limb.get_up_guide()
        if tip_guide and up_guide:
            try:
                direction = get_local_normalized_vector(base_guide, tip_guide)
                LOGGER.debug(f'direction: {direction}')
                pymel_limb.set_locked_attribute(AttributesEnum.DIRECTION,
                                                direction)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

            try:
                up_direction = get_local_normalized_vector(base_guide, up_guide)
                LOGGER.debug(f'up_direction: {up_direction}')
                pymel_limb.set_locked_attribute(AttributesEnum.UP_DIRECTION,
                                                up_direction)
            except ZeroDivisionError as e:
                LOGGER.warning(str(e))

            length = get_distance_between_items(base_guide, tip_guide)
            LOGGER.debug(f'length: {length}')
            pymel_limb.set_locked_attribute(AttributesEnum.LENGTH, length)
            # raise RuntimeError('TMP')

    @classmethod
    def delete_limb_guides(cls, pymel_limb, indent=0):
        """
        Delete all the guide elements of the given pymel limb and reset all its
        guides attributes
        """
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}pymel_limb: {pymel_limb}')
        guides = pymel_limb.get_guides()
        LOGGER.debug(f'{ind.nt(1)}guides: {guides}')
        if not guides:
            raise NoGuidesError(f'{ind.nt(2)}Limb {pymel_limb} does not have '
                                f'any guide to delete.')

        cls.unparent_child_limbs(pymel_limb)

        LOGGER.debug(f'{ind.nt(1)}Storing matrix from pymel_limb'
                    f' {pymel_limb}...')
        stored_matrix = pm.xform(pymel_limb, q=True, ws=True, m=True)
        LOGGER.debug(f'{ind.nt(1)}stored_matrix: {stored_matrix}')

        # store split guide's matrices
        # Create an instance of GuideBuilder
        limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
        guide_builder = limb_settings.get_guide_builder(pymel_limb)
        guide_builder.store_split_guides_matrices()

        # matrix = pm.xform(pymel_limb, q=True, ws=True, m=True)
        # follower_limbs = pymel_limb.get_followers()
        # for limb in follower_limbs:
        #     tip_guide = limb.get_tip_guide()
        #     matrix = pm.xform(tip_guide, q=True, ws=True, m=True)

        cls.store_limb_directions(pymel_limb)

        LOGGER.debug(f'Getting guides delete attributes: {pymel_limb}...')
        for attribute_name in pymel_limb.get_guides_delete_attributes():
            # if attribute_name in (AttributesEnum.FOLLOWER_GUIDES, ):
            #     LOGGER.info(f'Skipping attribute_name {attribute_name}.')
            #     continue
            LOGGER.debug(f'Guide delete attribute: {pymel_limb}.'
                        f'{attribute_name}')
            try:
                pymel_limb.delete_limb_elements(attribute_name)
            except pm.MayaAttributeError as e:
                LOGGER.warning(str(e))

        # matrix restore
        LOGGER.debug(f'{ind.nt()}Re-applying stored matrix to pymel_limb'
                    f' {pymel_limb}...')
        pm.xform(pymel_limb, ws=True, m=stored_matrix)
        cls._check_item_matrix(pymel_limb, stored_matrix)

    @staticmethod
    def delete_limb_mod(pymel_limb):
        raise NotImplementedError('TMP')

    @staticmethod
    def delete_limb_rig(pymel_limb, indent=0):
        ind = Indent(indent)
        LOGGER.debug(f'{ind.nt()}Deleting limb {pymel_limb} rig...')
        for attribute_name in pymel_limb.get_rig_delete_attributes():
            # if attribute_name in (AttributesEnum.FOLLOWER_GUIDES, ):
            #     LOGGER.info(f'Skipping attribute_name {attribute_name}.')
            #     continue
            LOGGER.debug(f'{ind.nt(1)}- {attribute_name}')
            try:
                LOGGER.debug(f'{ind.nt(2)}Trying to delete {attribute_name} '
                             f'limb elements...')
                count = pymel_limb.delete_limb_elements(attribute_name)
                LOGGER.debug(f'{ind.nt(3)}Deleted {count} elements.')
            except pm.MayaAttributeError as e:
                LOGGER.warning(f'{ind.nt(3)}{str(e)}')
        # pm.delete(
        #     pymel_limb.get_connected_elements(AttributesEnum.SYSTEM_NODES))
        # # if pymel_limb.otherType.get() == PymonkEnum.ROOT:
        # #     rig_grp = pymel_limb.get_system_nodes()[0]
        # #     pm.delete(rig_grp)
        # pymel_limb.reset_multi_attributes()

    @classmethod
    def get_limb_user_settings_attributes(cls, pymel_limb):
        # at_names = cls.get_settable_limb_attribute_names()
        at_names = AttributesEnum.USER_SETTINGS
        return (pymel_limb.get_attribute(at_name) for at_name in at_names)

    @classmethod
    def get_limb_user_setting_attributes_dict(cls, pymel_limb):
        """
        Get a dict with the names of every settable attribute of a
        PymelLimb as keys, and their current corresponding value.
        :return: dict of every settable attribute of a
        PymelLimb
        :rtype: dict
        """
        user_setting_dict = {}
        for attribute_name in AttributesEnum.USER_SETTINGS:
            if attribute_name == AttributesEnum.SIDE:
                user_setting_dict[attribute_name] = pymel_limb.get_side_name()
            else:
                try:
                    user_setting_dict[attribute_name] = \
                        pymel_limb.get_attribute(attribute_name).get()
                except pm.MayaAttributeError as e:
                    LOGGER.warning(f'{str(e)}. Adding it as a new attribute '
                                   f'to {pymel_limb}...')
                    attr_type = AttributesEnum.TYPES.get(attribute_name)
                    limb_settings = LimbSettings.get_from_pymel_limb(pymel_limb)
                    LOGGER.info(f'Getting default value from limb_settings '
                                f'{limb_settings}...')
                    dv = getattr(limb_settings, attribute_name)
                    LOGGER.info(f'dv: {dv}')
                    pymel_limb.add_attr(attr_type, attribute_name, dv=dv)
                    user_setting_dict[attribute_name] = \
                        pymel_limb.get_attribute(attribute_name).get()
        return user_setting_dict

    def recursive_delete_limb_guides(self, pymel_limb, indent=0):
        """
        Recursively delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.recursive_delete_limb_guides(child_limb, indent=indent + 1)
        try:
            self.delete_limb_guides(pymel_limb, indent=indent)
        except NoGuidesError as e:
            LOGGER.warning(str(e))

    def recursive_delete_limb_rig(self, pymel_limb):
        """
        Delete the guides of the given pymel limb and the guides
        of all its children
        """
        children_limbs = pymel_limb.get_children()
        for child_limb in children_limbs:
            self.recursive_delete_limb_rig(child_limb)
        self.delete_limb_rig(pymel_limb)
