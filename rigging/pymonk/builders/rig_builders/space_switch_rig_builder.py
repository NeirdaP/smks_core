from abc import abstractmethod
from smks_core.logging import LOGGER

from smks_core.rigging.constraint_switches import add_constraint_switch
from smks_core.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)


class SpaceSwitchRigBuilder(IkRigBuilder):
    """
    Space Switch Rig builder that creates space switch attributes.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    @property
    def ik_switch_holder(self):
        return self.ik_pv_anim

    @property
    def default_ik_parent_leader_index(self):
        return 1

    def _recursive_get_space_switch_leaders(self, limb, exceptions=('hip',
                                                                    'clavicle',
                                                                    'arm',
                                                                    'leg')):
        """
        returns all the elements we need for a constraint switch (parent
        controllers + World) through a recursive method.
        :param limb:
        :type limb: MayaLimbModelManager
        :return: list of leaders
        :rtype: list, tuple
        """
        assert isinstance(limb, MayaLimbModelManager), (
            f'Expected a limb of type MayaLimbModelManager, got: {limb} of '
            f'type {type(limb)}).')
        if limb.is_root:
            leaders_list = limb.fk_anims
            leaders_list.reverse()
            leaders_list.append('World')
            return leaders_list
        else:
            LOGGER.info(f'limb: {limb}')
            LOGGER.info(f'limb.fk_anims: {limb.fk_anims}')
            LOGGER.info(f'limb.fk_anims[-1]: {limb.fk_anims[-1]}')
            leaders_list = list()
            if limb.type not in exceptions:
                leaders_list.append(limb.fk_anims[-1])
            leaders_list.extend(self._recursive_get_space_switch_leaders(
                limb.parent, exceptions=exceptions))
        return leaders_list

    def _create_fk_orient_space_switch(self):
        switch_holder = self.fk_anims[0]
        constrained_null = switch_holder.getParent()
        LOGGER.debug(f'switch_holder: {switch_holder}')
        LOGGER.debug(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(self.parent,
                                                                exceptions=())
        LOGGER.debug(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('orient', ),
                              leader_items=leader_items,
                              constrained_items=(constrained_null, ),
                              control_object=switch_holder,
                              default_leader_index=0)

    def _create_fk_parent_space_switch(self):
        switch_holder = self.fk_anims[0]
        constrained_null = switch_holder.getParent()
        LOGGER.debug(f'switch_holder: {switch_holder}')
        LOGGER.debug(f'constrained_null: {constrained_null}')
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        LOGGER.debug(f'leader_items: {leader_items}')
        add_constraint_switch(constraint_types=('parent', ),
                              leader_items=leader_items,
                              constrained_items=(constrained_null, ),
                              control_object=switch_holder,
                              default_leader_index=0)

    def _create_ik_parent_space_switch(self):
        """
        Add a space switch attribute for each given constraint_types on ik
        pole vector controller of the limbs.
        """
        switch_holder = self.ik_switch_holder
        constrained_null = switch_holder.getParent()
        LOGGER.debug(f'switch_holder: {switch_holder}')
        LOGGER.debug(f'constrained_null: {constrained_null}')

        LOGGER.info(f'self.leader_items: {self.leader_items}')
        add_constraint_switch(
            constraint_types=('parent',),
            leader_items=self.leader_items,
            constrained_items=(constrained_null,),
            control_object=switch_holder,
            default_leader_index=self.default_ik_parent_leader_index)

    @abstractmethod
    def build(self):
        raise NotImplementedError('Builder Class deprecated, please refer to '
                                  'FkOrientSwitchRigBuilder or '
                                  'IkParentSwitchRigBuilder now.')
        # self._pre_build()
        # self._create_fk_space_switch()
        # try:
        #     self._create_ik_space_switch()
        # except (MissingPymelLimbAttributeError, SpaceSwitchCompatibilityError) as e:
        #     LOGGER.warning(str(e))
        # self._post_build()
