from abc import abstractmethod

import pymel.core as pm

from smks_core.utils.maya.attributes import set_default_value
from smks_core.utils.maya.constraint import ConstraintTypes

from smks_core.maya.rigging.constraint_switches import add_constraint_switch

from smks_core.maya.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.maya.rigging.pymonk.limbs.maya_limbs.maya_limb_model_manager import (
    MayaLimbModelManager)
from smks_core.maya.rigging.pymonk.builders.rig_builders.ik_rig_builder import (
    IkRigBuilder)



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

    def _recursive_get_space_switch_leaders(self, limb,
                                            exceptions=(PymonkEnum.HIP,
                                                        PymonkEnum.CLAVICLE,
                                                        PymonkEnum.ARM,
                                                        PymonkEnum.LEG)):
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
            leaders_list = list()
            if limb.type not in exceptions:
                leaders_list.append(limb.fk_anims[-1])
            leaders_list.extend(self._recursive_get_space_switch_leaders(
                limb.parent, exceptions=exceptions))
        return leaders_list

    def _create_fk_orient_space_switch(self):
        switch_holder = self.fk_anims[0]
        constrained_null = switch_holder.getParent()
        leader_items = self._recursive_get_space_switch_leaders(self.parent,
                                                                exceptions=())
        add_constraint_switch(constraint_types=(ConstraintTypes.ORIENT, ),
                              leader_items=leader_items,
                              constrained_items=(constrained_null, ),
                              control_object=switch_holder,
                              default_leader_index=0)

    def _create_fk_parent_space_switch(self):
        switch_holder = self.fk_anims[0]
        constrained_null = switch_holder.getParent()
        leader_items = self._recursive_get_space_switch_leaders(self.parent)
        add_constraint_switch(constraint_types=(ConstraintTypes.PARENT, ),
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
        add_constraint_switch(
            constraint_types=(ConstraintTypes.PARENT, ),
            leader_items=self.leader_items,
            constrained_items=(constrained_null,),
            control_object=switch_holder,
            default_leader_index=self.default_ik_parent_leader_index)

    @staticmethod
    def _set_space_switch_value(switch_holder, switch_type, limb_type,
                                set_dv=False):
        switch_attr = pm.PyNode(f'{switch_holder}.{switch_type}_leader')
        enum = switch_attr.getEnums()
        valid_keys = [key for key in enum.keys() if limb_type in key.lower()]
        amount = len(valid_keys)
        assert amount == 1, (f'Expected only one valid key, got {amount}: '
                             f'{valid_keys}.')
        valid_key = valid_keys[0]
        switch_attr.set(valid_key)
        if set_dv:
            dv = enum.get(valid_key)
            set_default_value(switch_attr, dv)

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
