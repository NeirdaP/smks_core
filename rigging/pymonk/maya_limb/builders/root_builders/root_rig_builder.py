import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError
from smks_core.rigging.display import set_auto_color

from smks_core.rigging.pymonk.maya_limb.builders.root_builders.root_mod_builder import RootModBuilder


class RootRigBuilder(RootModBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def create(self):
        LOGGER.info('Rigging {}...'.format(self.pymel_limb))
        if not self.pymel_limb.get_guides():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise MissingGuidesError(
                'No guides exist for this limb, please create them first.')
        # Check if some skin_joints connected to pymel_limb already exist
        if self.pymel_limb.get_skin_joints():
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingRigError(
                'Some joints already exist for Limb {}'.format(self.limb_name))

        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)

        controller = self.pymel_limb.get_controllers()
        if controller:
            set_auto_color(controller)
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')
        return
