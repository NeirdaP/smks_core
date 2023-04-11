import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.constraint_switches import add_constraint_switch
from smks_core.rigging.pymonk.maya_limb.builders.rig_builders.ik_rig_builder \
    import IkRigBuilder


class SpaceSwitchRigBuilder(IkRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, pymel_limb, limb_settings):
        super(SpaceSwitchRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _recursive_get_space_switch_leaders(self, pymel_limb):
        """
        returns all the elements we need for a constraint switch (parent
        controllers + World) through a recursive method.
        :param pymel_limb:
        :type pymel_limb:
        :return: list
        :rtype: list
        """
        if pymel_limb == self.root:
            leaders_list = pymel_limb.get_fk_controllers()
            leaders_list.append('World')
            return leaders_list
        else:
            leaders_list = [pymel_limb.get_fk_controllers()[-1]]
            leaders_list.extend(self._recursive_get_space_switch_leaders(
                pymel_limb.get_parent()))
        return leaders_list

    def _create_fk_space_switch(self):
        switch_holder = self.fk_controllers[0]
        constrained_null = switch_holder.getParent()
        LOGGER.info(f'switch_holder: {switch_holder}')
        LOGGER.info(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(
            self.parent_pymel_limb)
        LOGGER.info(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('orient', ),
                              leader_items=leader_items,
                              constrained_items=(constrained_null, ),
                              control_object=switch_holder,
                              default_leader_index=len(leader_items) - 1)

    def _create_ik_space_switch(self):
        switch_holder = self.ik_controllers[-1]
        constrained_null = switch_holder.getParent()
        LOGGER.info(f'switch_holder: {switch_holder}')
        LOGGER.info(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(
            self.parent_pymel_limb)
        LOGGER.info(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('orient',),
                              leader_items=leader_items,
                              constrained_items=(constrained_null,),
                              control_object=switch_holder,
                              default_leader_index=len(leader_items) - 1)

    def build(self):
        self._create_fk_space_switch()
        try:
            self._create_ik_space_switch()
        except (pm.MayaAttributeError, ConnectionError) as e:
            LOGGER.warning(str(e))

    def delete(self):
        pass
