from smks_core.logging import LOGGER
import pymel.core as pm
from smks_core.rigging.pymonk.limbs.maya_limb.pymel_limb import PymelLimb
from smks_core.rigging.create import FUNCTIONAL_TRANSFORMS


class LimbHierarchyError(Exception):
    def __init__(self, message):
        super(LimbHierarchyError, self).__init__(message)


class AbstractBuilder(object):
    def __init__(self, limb_loc):
        super(AbstractBuilder, self).__init__()
        self._limb_loc = limb_loc

        # Get every necessary information from given limb_loc
        self.root = self.limb_loc.root
        self.parent_limb_loc = self.limb_loc.get_parent()
        self.limb_name = self.limb_loc.name()
        self.limb_type = self.limb_loc.limb_type.get()
        self.limb_segments = self.limb_loc.segments.get()
        self.naming_convention = self.limb_loc.ui_naming_convention
        self.side_name = self.limb_loc.get_side_name()

        if not self.root:
            raise LimbHierarchyError('Missing root (self.root: {})'.format(
                self.root))

        LOGGER.info('self.parent_limb_loc: {}'.format(self.parent_limb_loc))
        LOGGER.info('self.limb_name: {}'.format(self.limb_name))
        LOGGER.info('self.limb_type: {}'.format(self.limb_type))
        LOGGER.info('self.limb_segments: {}'.format(self.limb_segments))
        LOGGER.info('self.naming_convention: {}'.format(self.naming_convention))
        LOGGER.info('self.side_name: {}'.format(self.side_name))

    @property
    def limb_loc(self):
        return self._limb_loc

    @limb_loc.setter
    def limb_loc(self, limb_loc_instance):
        if not isinstance(limb_loc_instance, PymelLimb):
            raise TypeError('Expected a limb_loc of type LimbLoc, '
                            'got {}'.format(type(limb_loc_instance)))
        self._limb_loc = limb_loc_instance

    def create_node(self, item_type, core_name, side=None, extra_part=''):
        node_name = self.naming_convention.get_name(core_name, item_type,
                                                    side=side,
                                                    extra_part=extra_part)
        node_type = FUNCTIONAL_TRANSFORMS.get(item_type)
        return pm.createNode(node_type, n=node_name)

    def create_group(self, core_name):
        new_group = self.create_node('transform', core_name)
        return new_group

    # @staticmethod
    # def override_color(shape, color):
    #     pm.setAttr(shape + '.overrideEnabled', 1)
    #     pm.setAttr(shape + '.overrideColor', color)
