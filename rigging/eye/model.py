from smks_core.rigging import naming_conventions as nc


class EyeModel(object):
    def __init__(self):
        super(EyeModel, self).__init__()

        # Default Settings
        self.definition = 32
        self.default_eyeball_sections = 16
        self.default_eyeball_ratio = 0.97
        self.radius = 1.0

        self.default_iris_radius = 3.0
        self.default_iris_fade = 5
        self.default_iris_radius_offset = 1.0
        self.default_iris_inner_depth = -1.0
        self.default_iris_outer_depth = -1.0
        self.default_iris_width = 10.0
        self.default_iris_height = 10.0

        self.default_pupil_radius = 7.0
        self.default_pupil_depth = 10.0
        self.default_pupil_width = 10.0
        self.default_pupil_height = 10.0

        self.default_specular_radius = 3
        self.default_specular_depth_ratio = 9.8
        self.default_specular_voffset = 3.5
        self.default_specular_hoffset = 3.5

        # Default Colors
        self.cornea_transparency = [0.9, 0.9, 0.9]
        self.eyeball_color = [0.9, 0.9, 0.9]
        self.iris_color = [0, 0.34615, 0.5]
        self.pupil_color = [0, 0, 0]
        self.specular_color = [1, 1, 1]

        # Shader Names
        self.naming_convention = nc.NamingConvention()
        self.eyeball_shader = 'eyeball_lambert'
        self.iris_shader = 'iris_lambert'
        self.pupil_shader = 'pupil_lambert'
        self.specular_shader = 'specular_lambert'

        # Building attributes
        self.side = None
        self.primary_axis = None
        self.primary_axis_name = None
        self.secondary_axis = None

        # Global groups
        self.global_setup_grp = None
        self.global_anim_grp = None
        self.global_msh_grp = None

        self.eye_loc = None

        # Eye groups
        self.system_grp = None
        self.anim_grp = None
        self.build_grp = None
        self.build_crv_grp = None
        self.revolve_build_crv_grp = None
        self.loft_build_crv_grp = None
        self.revolved_surf_grp = None
        self.lofted_surf_grp = None
        self.msh_grp = None

        # Attributes
        self.eye_radius_attr = None
        self.eyeball_aperture_attr = None
        self.eyeball_tip_attr = None
        self.iris_depth_attr = None
        self.aim_anim = None
        self.iris_depth_min_attr = None
        self.iris_depth_max_attr = None
        self.pupil_system_radius_attr = None

        # NURBs Curves
        self.eyeball_loft_build_crvs = None
        self.iris_outer_loft_build_crv = None
        self.iris_inner_loft_build_crv = None

        # NURBs Surfaces
        self.pupil_revolve_surf = None
        self.iris_system_outer_loft_build_crv = None
        self.eyeball_revolve_surf = None
