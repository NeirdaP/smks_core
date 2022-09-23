
class DefaultSettings(object):
    default_primary_axis = (1, 0, 0)
    default_secondary_axis = (0, 1, 0)

    definition = 32
    default_eyeball_sections = 16
    default_eyeball_ratio = 0.97
    default_radius = 1.0

    default_iris_radius = 3.0
    default_iris_fade = 5
    default_iris_radius_offset = 1.0
    default_iris_inner_depth = -1.0
    default_iris_outer_depth = -1.0
    default_iris_width = 10.0
    default_iris_height = 10.0

    default_pupil_radius = 7.0
    default_pupil_depth = 10.0
    default_pupil_width = 10.0
    default_pupil_height = 10.0

    default_specular_radius = 3
    default_specular_depth_ratio = 9.8
    default_specular_voffset = 3.5
    default_specular_hoffset = 3.5

    # Default Colors
    cornea_transparency = [0.9, 0.9, 0.9]

    # Shader Colors
    colors = {
        'eyeball': [0.9, 0.9, 0.9],
        'iris': [0, 0.34615, 0.5],
        'pupil': [0, 0, 0],
        'specular': [1, 1, 1],
    }
