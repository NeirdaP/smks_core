import pymel.core as pm

from smks_core.utils.maya.display import set_color, get_rgb_code_from_name

from smks_core.rigging import create

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes \
    import AttributesEnum
from smks_core.rigging.pymonk.maya_limb.builders.base.base_guide_builder import \
    BaseGuideBuilder
from smks_core.rigging.pymonk.maya_limb.pymel_limb_exceptions import \
    ExistingGuidesError
from smks_core.utils.maya.shaders import create_shader


class RootGuideBuilder(BaseGuideBuilder):
    def __init__(self, pymel_limb, limb_settings):
        super(RootGuideBuilder, self).__init__(pymel_limb, limb_settings)
        self.name_args['core_name'] = ''

        self.controller_settings = {
            self.first_controller_name: {'color': 'green'},
            self.second_controller_name: {'shape': 'Arrow4'},
            self.third_controller_name: {'shape': 'Fly'},
        }

    def _create_guide_helpers_grp(self):
        """
        create a new group and connect it in the PymelLimb.guide_helpers_grp
        attribute
        """
        self.guide_helpers_grp = self._create_global_group('guide_helpers')
        self.guide_helpers_grp.overrideEnabled.set(1)
        self.guide_helpers_grp.overrideDisplayType.set(2)

    def _create_guide_controllers(self):
        for i, guide_joint in enumerate(self.guide_joints):
            extra_part = self.controller_names[i]
            ctrl_dict = self.controller_settings.get(extra_part)
            color = ctrl_dict.get('color', 'yellow')
            shape_preset = ctrl_dict.get('shape', 'Square')
            shapes = self._create_joint_shape(joint=guide_joint,
                                              shape_preset=shape_preset,
                                              color=color)

    def _create_groups(self):
        self.guides_root_grp = self._create_global_group('guides_root')
        self.guides_grp = self._create_global_group('guides')
        self.guide_joints_grp = self._create_global_group('guide_joints')
        self._create_guide_helpers_grp()

    @staticmethod
    def _create_guide_shader(core_name, color):
        shader_name = f'{core_name}_guide_lambert'
        guide_shader, guide_shading_engine = create_shader(
            shader_type='lambert', shader_name=shader_name, use_existing=True)
        guide_shader.incandescence.set(get_rgb_code_from_name(color))
        guide_shader.transparency.set([1, 1, 1])
        return shader_name

    def _parent_groups(self):
        pm.parent(self.guides_grp, self.guides_root_grp)
        pm.parent(self.guide_helpers_grp, self.guides_root_grp)
        pm.parent(self.guide_joints_grp, self.guides_root_grp)

    def _create_guide_node(self, extra_part):
        """
        Create a single guide node and connect it ti the pymel_Limb
        Return an appropriate name for specific guide_node, based on the
        current segment value (i) and the total amount of segments the limb has.
        """
        guide = create.frame(parent=self.guides_grp,
                             scale=(self.length,) * 3, **self.name_args)
        # Connect new guide to limb_loc specific attribute
        self.pymel_limb.connect_multi_element(guide, AttributesEnum.GUIDES)
        return guide

    def _create_base_or_split_node(self, i):
        """
        Create either a base or a split guide node
        (to create tip node, use _create_tip_node method)
        :param i: node index
        """
        extra_part = self.controller_names[i]
        ctrl_dict = self.controller_settings.get(extra_part)
        guide = self._create_guide_node(extra_part=extra_part)
        color = ctrl_dict.get('color', 'yellow')
        set_color(guide, color)

    def _create_guides(self):
        """
        Create guides for as many segments as limb has + 1 for the tip guide
        :return:
        :rtype:
        """
        # for i in range(self.limb_segments):
        self._create_base_or_split_node(0)

    def _create_guide_joints(self):
        parent = self.guide_joints_grp
        for i in range(self.limb_segments):
            # self._create_base_or_split_node(i)
            extra_part = self.controller_names[i]
            parent = self._create_guide_joint(
                extra_part, parent=parent,
                pymonk_type=AttributesEnum.GUIDE_JOINTS)

    def create(self):
        """
        Create one or more guides from limb_loc stored data
        """
        # Check if some guides connected to limb_loc already exist
        if self.guides:
            # raise an error to avoid the creation of guides on top of previous
            # guides
            raise ExistingGuidesError(
                'Some guides already exist for Limb {}'.format(self.limb_name))

        self._create_groups()
        self._parent_groups()
        self._create_guides()
        self._create_guide_joints()
        self._create_guide_controllers()

    def post_create(self):
        pass
