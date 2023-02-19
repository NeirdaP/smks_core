import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import create
from smks_core.utils.maya import display
from smks_core.rigging import rig_tools
from smks_core.rigging import ACTOR_DIRECTION
from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.attributes import create_global_scale_null

from smks_core.rigging.pymonk.pymonk_enum import PymonkEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    MissingGuidesError
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingRigError

from ..base_builder import BaseBuilder


class RootRigBuilder(BaseBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootRigBuilder, self).__init__(pymel_limb, limb_settings)

    def _create_root_elements(self):
        # actor.actorize()
        # """Create a position and traj anim controllers from selected items."""
        DEFAULT_SHAPE = 'Square'
        DEFAULT_COLOR = 'yellow'
        size = -1
        add_fly = False
        add_setup_root_grp = True
        add_anim_grp = True
        add_skin_grp = True

        # no need to define naming_convention as it is already in the
        # __init__ method of the mother class BaseBuilder
        # naming_convention = DEFAULT_NAMING_CONVENTION

        anims = []
        setup_root_grp = None
        if add_setup_root_grp:
            # setup_root_grp = actor.get_grp(
            #     'setup_root', naming_convention=naming_convention)

            # Create groups with the dedicated method from BaseBuilder (which
            # already knows the appropriate naming convention)
            setup_root_grp = self.create_core_group('setup_root')
            self.pymel_limb.connect_element(setup_root_grp,
                                            AttributesEnum.SYSTEM_NODES)
            # system_grp = actor.get_grp(
            #     'system', naming_convention=naming_convention)
            system_grp = self.create_core_group('system')
            self.pymel_limb.connect_element(system_grp,
                                            AttributesEnum.SYSTEM_NODES)
            pm.parent(system_grp, setup_root_grp)
            pm.hide(system_grp)

        # Define anim_grp -----------------------------------------------------
        anim_grp = None
        if add_anim_grp:
            # anim_grp = actor.get_grp('anim', naming_convention=naming_convention)
            anim_grp = self.create_core_group('anim')
            self.pymel_limb.connect_element(anim_grp,
                                            AttributesEnum.SYSTEM_NODES)
            if setup_root_grp:
                pm.parent(anim_grp, setup_root_grp)

        # Define skin_grp -----------------------------------------------------
        if add_skin_grp:
            # skin_grp = actor.get_grp('skin',
            #                          naming_convention=naming_convention)
            skin_grp = self.create_core_group('skin')
            self.pymel_limb.connect_element(skin_grp,
                                            AttributesEnum.SKIN_JOINTS)
            if setup_root_grp:
                pm.parent(skin_grp, setup_root_grp)
        # -------------------------------------------------------------------------

        CONTROLLERS_DICT = {
            self.naming_convention.get_first_controller_name(): {
                'color': 'green'},
            self.naming_convention.get_second_controller_name(): {
                'shape': 'Arrow4'},
            self.naming_convention.get_third_controller_name(): {
                'shape': 'Fly'},
        }
        settings = [
            self.naming_convention.get_first_controller_name(),
            self.naming_convention.get_second_controller_name()
        ]
        if add_fly:
            settings.append(self.naming_convention.get_third_controller_name())

        for core_name in settings:
            ctrl_dict = CONTROLLERS_DICT.get(core_name)
            shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

            anim = create.controller(
                core_name=core_name,
                naming_convention=self.naming_convention,
                side='center',
                scale=(size, ) * 3,
                shape_direction=tuple(ACTOR_DIRECTION),
                shape_preset=shape_preset,
                line_width=2
            )
            self.pymel_limb.connect_element(anim,
                                            AttributesEnum.CONTROLLERS)
            # Set controller color
            color = ctrl_dict.get('color', DEFAULT_COLOR)
            display.set_color(anim, color)

            anim = pm.PyNode(anim)
            if anims:
                pm.parent(anim, anims[-1])
                null = rig_tools.add_null(
                    anim, naming_convention=self.naming_convention)
                self.pymel_limb.connect_element(null,
                                                AttributesEnum.SYSTEM_NODES)
            else:
                if anim_grp:
                    pm.parent(anim, anim_grp)
                else:
                    if setup_root_grp:
                        pm.parent(anim, setup_root_grp)
            anims.append(anim)
        add_scale_attributes(anims[0])
        global_scale_null = create_global_scale_null(pos_anim=anims[-1])
        self.pymel_limb.connect_element(global_scale_null,
                                        AttributesEnum.SYSTEM_NODES)

    def _create_rig(self):
        # create the whole rig of this limb
        if self.limb_type == PymonkEnum.ROOT:
            self._create_root_elements()

    def _reparent_child(self, child_limb):
        LOGGER.info('reparent_child')
        LOGGER.info('child_limb : {}'.format(child_limb))
        child_mirror = False
        last_joint_mirror = self.pymel_limb.get_skin_joints()[-1]
        last_ctrl_mirror = self.pymel_limb.get_controllers()[-1]
        if pm.hasAttr(child_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
            child_mirror = True
            if pm.hasAttr(self.pymel_limb, AttributesEnum.SKIN_JOINTS_MIRROR):
                last_joint_mirror = self.pymel_limb.get_skin_joints_mirror()[-1]
                last_ctrl_mirror = self.pymel_limb.get_controllers_mirror()[-1]
        # reparent joints
        pm.parent(child_limb.get_skin_joints()[0],
                  self.pymel_limb.get_skin_joints()[-1])

        if child_mirror:
            pm.parent(child_limb.get_skin_joints_mirror()[0],
                      last_joint_mirror)

        if child_limb.get_controllers():
            child_ctrl_null = pm.listRelatives(
                child_limb.get_controllers()[0], p=True)[0]
            if pm.getAttr(self.parent_pymel_limb.ik_fk) == 1:
                pm.parentConstraint(self.pymel_limb.get_skin_joints()[-1],
                                    child_ctrl_null,
                                    mo=True)
                if child_mirror:
                    child_ctrl_null_mirror = pm.listRelatives(
                        child_limb.get_controllers_mirror()[0], p=True)[0]
                    pm.parentConstraint(last_joint_mirror,
                                        child_ctrl_null_mirror,
                                        mo=True)
            else:
                if pm.getAttr(self.pymel_limb.ik_fk) == 0:
                    pm.parent(child_ctrl_null,
                              self.pymel_limb.get_controllers()[-1])
                    if child_mirror:
                        child_ctrl_null_mirror = pm.listRelatives(
                            child_limb.get_controllers_mirror()[0], p=True)[0]
                        pm.parent(child_ctrl_null_mirror, last_ctrl_mirror)

    def create(self):
        print('')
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

        self._create_rig()
        for child in self.pymel_limb.get_children():
            if child.get_skin_joints():
                self._reparent_child(child)
        LOGGER.info('{} Rig Done.'.format(self.pymel_limb))
        print('')
        return
