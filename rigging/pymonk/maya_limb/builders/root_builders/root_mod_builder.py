import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging import create
from smks_core.rigging.pymonk.maya_limb.builders.base_rig_builder import \
    BaseRigBuilder
from smks_core.utils.maya import display
from smks_core.rigging import rig_tools
from smks_core.rigging import ACTOR_DIRECTION
from smks_core.rigging.attributes import add_scale_attributes
from smks_core.rigging.attributes import create_global_scale_null

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.pymel_limb_properties import \
    item_root_limb_property


class RootModBuilder(BaseRigBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootModBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''

    @property
    def first_controller_name(self):
        return self.naming_convention.get_first_controller_name()

    @property
    def second_controller_name(self):
        return self.naming_convention.get_second_controller_name()

    @property
    def third_controller_name(self):
        return self.naming_convention.get_third_controller_name()

    rig_root_grp = item_root_limb_property('rig_root_grp', None)
    system_grp = item_root_limb_property('system_grp', None)
    anim_grp = item_root_limb_property('anim_grp', None)
    skin_grp = item_root_limb_property('skin_grp', None)
    msh_grp = item_root_limb_property('msh_grp', None)
    global_scale_null = item_root_limb_property('global_scale_null', None)

    def _create_root_elements(self):
        # actor.actorize()
        # """Create a position and traj anim controllers from selected items."""
        DEFAULT_SHAPE = 'Square'
        DEFAULT_COLOR = 'yellow'
        size = -1
        add_fly = False
        add_skin_grp = True
        add_rig_root_grp = True
        add_anim_grp = True
        add_msh_grp = True

        # no need to define naming_convention as it is already in the
        # __init__ method of the mother class BaseBuilder
        # naming_convention = DEFAULT_NAMING_CONVENTION

        anims = []
        if add_rig_root_grp:
            # Create groups with the dedicated method from BaseBuilder (which
            # already knows the appropriate naming convention)
            self.rig_root_grp = self._create_global_group(
                self.naming_convention.CoreElement.RIG_ROOT)
            self.system_grp = self._create_global_group('system')
            pm.parent(self.system_grp, self.rig_root_grp)
            pm.hide(self.system_grp)

        # Define anim_grp -----------------------------------------------------
        anim_grp = None
        if add_anim_grp:
            # anim_grp = actor.get_grp('anim', naming_convention=naming_convention)
            # anim_grp = self.create_core_group('anim')
            self.anim_grp = self._create_global_group('anim')
            # self.root.connect_element(anim_grp, AttributesEnum.SYSTEM_NODES)
            if self.rig_root_grp:
                pm.parent(self.anim_grp, self.rig_root_grp)

        # Define skin_grp -----------------------------------------------------
        if add_skin_grp:
            # skin_grp = actor.get_grp('skin',
            #                          naming_convention=naming_convention)
            # skin_grp = self.create_core_group('skin')
            self.skin_grp = self._create_global_group('skin')
            # self.root.connect_element(self.skin_grp, AttributesEnum.SKIN_JOINTS)
            if self.rig_root_grp:
                pm.parent(self.skin_grp, self.rig_root_grp)
        # -------------------------------------------------------------------------

        if add_msh_grp:
            self.msh_grp = self._create_global_group('msh')

        controllers_dict = {
            self.first_controller_name: {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name: {'shape': 'Fly'},
        }
        settings = [self.first_controller_name, self.second_controller_name]
        if add_fly:
            settings.append(self.third_controller_name)

        last_anim = self.anim_grp
        for i, core_name in enumerate(settings):
            ctrl_dict = controllers_dict.get(core_name)
            shape_preset = ctrl_dict.get('shape', DEFAULT_SHAPE)

            null = self.create_null(core_name, parent=last_anim)
            anim = self.create_controller(
                name=core_name, shape_direction=tuple(ACTOR_DIRECTION),
                shape_preset=shape_preset,
                parent=null)
            if not i:
                add_scale_attributes(anims[0])
            last_anim = anim

            # Set controller color
            color = ctrl_dict.get('color', DEFAULT_COLOR)
            display.set_color(anim, color)

            # anim = pm.PyNode(anim)
            # if anims:
            #     pm.parent(anim, anims[-1])
            #
            #     null = rig_tools.add_null(
            #         anim, naming_convention=self.naming_convention)
            #     self.root.connect_multi_element(null,
            #                                     AttributesEnum.SYSTEM_NODES)
            # else:
            #     if anim_grp:
            #         pm.parent(anim, anim_grp)
            #     else:
            #         if self.rig_root_grp:
            #             pm.parent(anim, self.rig_root_grp)
            anims.append(anim)

        self.global_scale_null = create_global_scale_null(pos_anim=anims[-1])

    def create(self):
        LOGGER.info(f'Creating Mod for {self.pymel_limb}...')
        # create the whole mod elements of this limb
        self._create_root_elements()
