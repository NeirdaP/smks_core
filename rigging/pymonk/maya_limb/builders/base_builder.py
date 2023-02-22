import pymel.core as pm
from smks_core.rigging.elements import RigElements
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MultipleChildrenLimbsError
from smks_core.rigging.create import group


class LimbHierarchyError(Exception):
    def __init__(self, message):
        super(LimbHierarchyError, self).__init__(message)


class BaseBuilder(object):

    def __init__(self, pymel_limb, limb_settings):
        super(BaseBuilder, self).__init__()
        self._pymel_limb = pymel_limb
        self._limb_settings = limb_settings

        # Get every necessary information from given limb_loc
        self.root = self.pymel_limb.root
        self.parent_pymel_limb = self.pymel_limb.get_parent()
        self.children_pymel_limbs = self.pymel_limb.get_children()
        self.limb_name = self.pymel_limb.label
        self.limb_type = self.pymel_limb.otherType.get()
        self.limb_segments = self.pymel_limb.segments.get()
        self.naming_convention = self.pymel_limb.naming_convention
        self.side_name = self.pymel_limb.get_side_name()
        self.ik_fk = self.pymel_limb.ik_fk.get()
        self.color = self.pymel_limb.color.get()

        self.base_position = pm.xform(self.pymel_limb, q=True, ws=True, t=True)

        self.aim_vector = self.pymel_limb.aim_vector.get()
        self.up_vector = self.pymel_limb.up_vector.get()

        self.direction = self.pymel_limb.direction.get()
        self.up_direction = self.pymel_limb.up_direction.get()

        # from limb_settings
        self.length = limb_settings.length
        if hasattr(limb_settings, 'width'):
            self.width = limb_settings.width
        else:
            self.width = None

        if not self.root:
            raise LimbHierarchyError('Missing root (self.root: {})'.format(
                self.root))

    @property
    def pymel_limb(self):
        return self._pymel_limb

    # @property
    # def root_pymel_limb(self):
    #     return self.pymel_limb.root

    @property
    def limb_settings(self):
        return self._limb_settings

    @property
    def child_pymel_limb(self):
        if not self.children_pymel_limbs:
            return None
        if len(self.children_pymel_limbs) > 1:
            raise MultipleChildrenLimbsError(
                '{} has more than one child.'.format(self.pymel_limb))

        return self.children_pymel_limbs[0]
    #
    # @pymel_limb.setter
    # def pymel_limb(self, limb_loc_instance):
    #     if not isinstance(limb_loc_instance, PymelLimb):
    #         raise TypeError('Expected a limb_loc of type LimbLoc, '
    #                         'got {}'.format(type(limb_loc_instance)))
    #     self._pymel_limb = limb_loc_instance

    def _get_name(self, item_type, extra_part=''):
        return self.naming_convention.get_name(
            core_name=self.limb_name,
            item_type=item_type,
            side=self.side_name,
            extra_part=extra_part)

    def create_node(self, item_type, extra_part=''):
        # node_name = self.naming_convention.get_name(core_name, item_type,
        #                                             side=side,
        #                                             extra_part=extra_part)
        node_name = self.naming_convention.get_name(
            core_name=self.limb_name,
            item_type=item_type,
            side=self.side_name,
            extra_part=extra_part)
        transform_type = RigElements.transform_type(item_type)
        if transform_type:
            return pm.createNode(transform_type, n=node_name)
        else:
            return pm.createNode(item_type, n=node_name)

    def create_group(self, core_name):
        new_group = self.create_node('group', core_name)
        return new_group

    def create_core_group(self, core_name, parent=None):
        """
        Create a single group that does not automatically hold the limb name
        :param core_name: core name of the new group
        :type core_name: str
        :param parent: parent (optional)
        :type parent: pm.Transform, pm.Joint
        :return: new group
        :rtype: pm.Transform
        """
        return group(
            core_name=core_name, parent=parent,
            naming_convention=self.naming_convention)

    # @staticmethod
    # def override_color(shape, color):
    #     pm.setAttr(shape + '.overrideEnabled', 1)
    #     pm.setAttr(shape + '.overrideColor', color)
