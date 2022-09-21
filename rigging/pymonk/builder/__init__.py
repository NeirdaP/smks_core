import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.utils.maya import pymel_tools
from .limb_loc import LimbLoc
from .guide import GuideBuilder
from .rig import RigBuilder
from .guide import ExistingGuidesError


# LimbLoc functions
def get_limb_loc(name):
    """
    Return a LimbLoc from a given name, whether it exists or not. If it
    exists, return an instance of the LimbLoc PymelNode, and if not, create
    one and return it.
    :param name: Name of the desired LimbLoc
    :type name: str
    :return: new or already existing LimbLoc Pymel instance
    :rtype: LimbLoc
    """
    LOGGER.info('Getting LimbLoc instance from name {} ...'.format(name))
    limb_loc_instance = pymel_tools.get_virtual_instance_from_name(name,
                                                                   LimbLoc)
    LOGGER.info('limb_loc: {}'.format(limb_loc_instance))
    return limb_loc_instance


def list_limb_locs():
    """
    List all existing instances of CharLoc in the scene.
    This function needs to be decorated with registrer_virtual_class decorator.
    :return: All instances of CharLoc in the scene.
    :rtype: list
    """
    return pymel_tools.list_virtual_instances(LimbLoc)


def get_limb_locs_of_type(limb_type):
    """
    Return a list of limb_loc instances of the given limb_type
    :param limb_type: limb_type
    :type limb_type: str, unicode
    :return: list of limb_loc instances
    :rtype: list
    """
    limb_locs_of_type = []
    for _limb_loc in list_limb_locs():
        if _limb_loc.limb_type.get() == limb_type:
            limb_locs_of_type.append(_limb_loc)
    return limb_locs_of_type


def list_root_locs():
    """
    Return a list of root_locs
    :return:
    :rtype:
    """
    root_locs = []
    for _limb_loc in list_limb_locs():
        if _limb_loc.limb_type.get() == 'root':
            root_locs.append(_limb_loc)
    return root_locs


def limb_loc_hierarchy_to_dict(limb_loc):
    """
    turn the maya hierarchy from the limb_loc into a dict that will include the
    values in the safe model (obsolete ?) and it's children
    :param limb_loc: LimbLoc instance
    :type limb_loc: LimbLoc
    :return: dict
    """
    if not isinstance(limb_loc, LimbLoc):
        raise TypeError('Expected a LimbLoc, got {}'.format(type(limb_loc)))

    hierarchy_dict = {
        'safe_model': str(limb_loc._safe_model.get())
    }
    if not pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
        hierarchy_dict['children'] = []
    else:
        children_dict = {}
        for child_loc in pm.listRelatives(limb_loc_name, type=pm.nt.Transform):
            # recursive function to get all the informations from the children
            children_dict[str(child_loc)] = limb_loc_hierarchy_to_dict(
                str(child_loc))
        hierarchy_dict['children'] = children_dict
    return hierarchy_dict


def limb_loc_property(node_type, node=None):
    """
    Add a settable property on model

    :return: class property
    :rtype: property
    """
    @property
    def pro(self):
        LOGGER.debug('Getting {} ({}) val...'.format(node_type, type(node_type)))
        if not self.eye_loc:
            raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
        # return self.eye_loc.get_value(node_type)
        return self.eye_loc.get_limb_loc_attribute_single_connection(node_type)

    if node is None:
        @pro.setter
        def pro(self, node):
            LOGGER.warning('Setting {} ({}) to None.'.format(node_type, type(node_type)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            # self.eye_loc.set_value(node_type, node)
            self.eye_loc.connect_node(node, node_type)
    else:
        @pro.setter
        def pro(self, node):
            LOGGER.debug('Setting {} ({}) to val: {} ({}).'.format(
                node_type, type(node_type), node, type(node)))
            LOGGER.debug('self.eye_loc: {} ({})'.format(
                self.eye_loc, type(self.eye_loc)))
            if not self.eye_loc:
                raise RuntimeError('No self.eye_loc: {}'.format(self.eye_loc))
            # self.eye_loc.set_value(node_type, node)
            self.eye_loc.connect_node(node, node_type)

            LOGGER.debug('Getting output_val back...')
            output_val = self.eye_loc.get_value(node_type)
            LOGGER.debug('output_val: {}'.format(output_val, type(output_val)))
    return pro
