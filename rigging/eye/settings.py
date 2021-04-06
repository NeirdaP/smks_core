
class Default(object):
    def __init__(self):
        super(Default, self).__init__()
        # Default Settings
        self.default_primary_axis = (1, 0, 0)
        self.default_secondary_axis = (0, 1, 0)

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

        # Shader Colors
        self.colors = {
            'eyeball': [0.9, 0.9, 0.9],
            'iris': [0, 0.34615, 0.5],
            'pupil': [0, 0, 0],
            'specular': [1, 1, 1],
        }

    def get(self, key):
        return self.__dict__.get(key)
