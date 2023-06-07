import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.constraint_switches import add_constraint_switch
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    SpaceSwitchCompatibilityError


class SpaceSwitchRigBuilder(IkRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(SpaceSwitchRigBuilder, self).__init__(pymel_limb, limb_settings)

    @property
    def ik_switch_holder(self):
        return self.ik_pv_anim

    def _recursive_get_space_switch_leaders(self, pymel_limb):
        """
        returns all the elements we need for a constraint switch (parent
        controllers + World) through a recursive method.
        :param pymel_limb:
        :type pymel_limb: PymelLimb
        :return: list of leaders
        :rtype: list, tuple
        """
        if pymel_limb == self.root:
            leaders_list = pymel_limb.get_fk_anims()
            leaders_list.append('World')
            return leaders_list
        else:
            leaders_list = [pymel_limb.get_fk_anims()[-1]]
            leaders_list.extend(self._recursive_get_space_switch_leaders(
                pymel_limb.get_parent()))
        return leaders_list

    def _create_fk_space_switch(self):
        switch_holder = self.fk_anims[0]
        constrained_null = switch_holder.getParent()
        LOGGER.debug(f'switch_holder: {switch_holder}')
        LOGGER.debug(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(
            self.parent_pymel_limb)
        LOGGER.debug(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('orient', ),
                              leader_items=leader_items,
                              constrained_items=(constrained_null, ),
                              control_object=switch_holder,
                              default_leader_index=0)

    def _create_ik_space_switch(self):
        """
        Add a space switch attribute for each given constraint_types on ik
        pole vector controller of the limb.
        """
        switch_holder = self.ik_switch_holder
        constrained_null = switch_holder.getParent()
        LOGGER.debug(f'switch_holder: {switch_holder}')
        LOGGER.debug(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(
            self.parent_pymel_limb)
        LOGGER.debug(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('parent',),
                              leader_items=leader_items,
                              constrained_items=(constrained_null,),
                              control_object=switch_holder,
                              default_leader_index=1)

    def build(self):
        self._pre_build()
        self._create_fk_space_switch()
        try:
            self._create_ik_space_switch()
        except (pm.MayaAttributeError,
                ConnectionError,
                SpaceSwitchCompatibilityError) as e:
            LOGGER.warning(str(e))
        self._post_build()

    def delete(self):
        pass
