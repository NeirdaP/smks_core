print 'eye_model'


class EyeModel(object):
    def __init__(self):
        print 'EyeModel: {}'.format(EyeModel)
        print 'self: {}'.format(self)
        super(EyeModel, self).__init__()

        # Default Settings

        self.val_data = {}
        self.safe_val_data = {}
        self.type_data = {}

        # self.primary_axis = None
        # self.secondary_axis = None
        # self.naming_convention = None

        # # Building attributes
        # self.side = None
        # self.primary_axis_name = None

        # # Global groups
        # self.global_setup_grp = None
        # self.global_anim_grp = None
        # self.global_msh_grp = None

        # self.eye_loc = None

        # # Eye groups
        # self.system_grp = None
        # self.anim_grp = None
        # self.build_grp = None
        # self.build_crv_grp = None
        # self.revolve_build_crv_grp = None
        # self.loft_build_crv_grp = None
        # self.revolved_surf_grp = None
        # self.lofted_surf_grp = None
        # self.msh_grp = None

        # # Attributes
        # self.eye_radius_attr = None
        # self.eyeball_aperture_attr = None
        # self.eyeball_tip_attr = None
        # self.iris_depth_attr = None
        # self.aim_anim = None
        # self.iris_depth_min_attr = None
        # self.iris_depth_max_attr = None
        # # self.pupil_system_radius_attr = None

        # # NURBs Curves
        # self.eyeball_loft_build_crvs = None
        # self.iris_outer_loft_build_crv = None
        # self.iris_inner_loft_build_crv = None

        # # NURBs Surfaces
        # self.pupil_revolve_surf = None
        # self.iris_system_outer_loft_build_crv = None
        # self.eyeball_revolve_surf = None
