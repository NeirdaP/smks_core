from smks_core.src.maya.nodes.attributes.attribute_types import (BoolAttr,
                                                                 DoubleAttr,
                                                                 MultiAttr,
                                                                 ShortAttr)


class EyeLimbAttribute:
    DEFINITION = ShortAttr('definition',
                           min_value=1,
                           keyable=False)
    EYE_RADIUS = DoubleAttr('eye_radius',
                            min_value=0.01,
                            max_value=None,
                            dv=1.0,
                            keyable=True)
    LOC_SIZE = DoubleAttr('loc_size',
                          min_value=0.01,
                          max_value=None,
                          dv=2)

    # Cornea sub part attributes
    CORNEA_MSH = BoolAttr('cornea_msh')
    CORNEA_SYSTEM_MSH = BoolAttr('cornea_system_msh')

    # Eyeball sub part attributes
    EYEBALL_REVOLVE_CRV = BoolAttr('eyeball_revolve_crv')
    EYEBALL_REVOLVE_CRV_NODE = BoolAttr('eyeball_revolve_crv_node')
    EYEBALL_REVOLVE_SURF = BoolAttr('eyeball_revolve_surf')
    EYEBALL_MSH = BoolAttr('eyeball_msh')
    EYEBALL_SYSTEM_MSH = BoolAttr('eyeball_system_msh')

    EYEBALL_RATIO = DoubleAttr('eyeball_ratio',
                               min_value=0.01,
                               max_value=1.0,
                               dv=0.97,
                               keyable=True)

    # Pupil sub part attributes
    PUPIL_REVOLVE_SURF = BoolAttr('pupil_revolve_surf')
    PUPIL_MSH = BoolAttr('pupil_msh')
    PUPIL_SYSTEM_MSH = BoolAttr('pupil_system_msh')
    # Pupil Setting attributes
    PUPIL_RADIUS = DoubleAttr('pupil_radius',
                              min_value=0,
                              max_value=10,
                              dv=7.0,
                              keyable=True)
    PUPIL_DEPTH = DoubleAttr('pupil_depth',
                             min_value=0,
                             max_value=10,
                             dv=10.0,
                             keyable=True)
    PUPIL_HEIGHT = DoubleAttr('pupil_height',
                              min_value=0,
                              max_value=10,
                              dv=10.0,
                              keyable=True)
    PUPIL_WIDTH = DoubleAttr('pupil_width',
                             min_value=0,
                             max_value=10,
                             dv=10.0,
                             keyable=True)

    REAL_PUPIL_RADIUS = DoubleAttr('real_pupil_radius', keyable=True)
    REAL_SPECULAR_RADIUS = DoubleAttr('real_specular_radius', keyable=True)

    # Iris sub part attributes
    IRIS_INNER_LOFT_BUILD_CRV = BoolAttr('iris_inner_loft_build_crv')
    IRIS_OUTER_LOFT_BUILD_CRV = BoolAttr('iris_outer_loft_build_crv')
    IRIS_MSH = BoolAttr('iris_msh')
    IRIS_SYSTEM_MSH = BoolAttr('iris_system_msh')
    IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV = BoolAttr(
            'iris_system_outer_loft_build_crv')
    IRIS_SYSTEM_OUTER_LOFT_BUILD_CRV_NODE = BoolAttr(
            'iris_system_outer_loft_build_crv_node')
    # Iris Setting attributes
    IRIS_RADIUS = DoubleAttr('iris_radius',
                             min_value=0,
                             max_value=10,
                             dv=5.0,
                             keyable=True)
    IRIS_FADE = DoubleAttr('iris_fade',
                             min_value=0,
                             max_value=10,
                             dv=3.0,
                             keyable=True)
    IRIS_RADIUS_OFFSET = DoubleAttr('iris_radius_offset',
                             min_value=0,
                             max_value=10,
                             dv=1.0,
                             keyable=True)
    IRIS_INNER_DEPTH = DoubleAttr('iris_inner_depth',
                             min_value=-10,
                             max_value=10,
                             dv=-1.0,
                             keyable=True)
    IRIS_OUTER_DEPTH = DoubleAttr('iris_outer_depth',
                             min_value=-10,
                             max_value=10,
                             dv=-1.0,
                             keyable=True)

    IRIS_WIDTH = DoubleAttr('iris_width',
                             min_value=0,
                             max_value=10,
                             dv=10.0,
                             keyable=True)

    IRIS_HEIGHT = DoubleAttr('iris_height',
                             min_value=0,
                             max_value=10,
                             dv=10.0,
                             keyable=True)


    SPECULAR_MSH = BoolAttr('specular_msh')
    SPECULAR_SYSTEM_MSH = BoolAttr('specular_system_msh')

    SPECULAR_RADIUS = DoubleAttr('specular_radius',
                              min_value=0.001,
                              max_value=10,
                              dv=3.0,
                              keyable=True)
    SPECULAR_DEPTH_RATIO = DoubleAttr('specular_depth_ratio',
                             min_value=-10,
                             max_value=10,
                             dv=9.8,
                             keyable=True)
    SPECULAR_VERTICAL_OFFSET = DoubleAttr('specular_vertical_offset',
                              min_value=-10,
                              max_value=10,
                              dv=3.5,
                              keyable=True)
    SPECULAR_HORIZONTAL_OFFSET = DoubleAttr('specular_horizontal_offset',
                             min_value=-10,
                             max_value=10,
                             dv=3.5,
                             keyable=True)

    SPECULAR_DEPTH = DoubleAttr('specular_depth', keyable=True)

    # Abstract Nurbs Attributes
    EYEBALL_LOFT_BUILD_CRVS = MultiAttr('eyeball_loft_build_crvs')

    EYE_SYSTEM_SKIN = BoolAttr('eye_system_skin')


    CARTOON_STYLE = BoolAttr('cartoon_style',
                             tooltip='Create complexe sphere eyes including '
                                     'pupil, iris, eyeball, cornea and '
                                     'specular')
    HERGE_STYLE = BoolAttr('herge_style', tooltip='Create simple ellipse '
                                                  'shape eyes')

    REVOLVE_BUILD_CRV_GRP = BoolAttr('revolve_build_crv_grp')
    REVOLVE_SURF_GRP = BoolAttr('revolved_surf_grp')
    LOFT_BUILD_CRV_GRP = BoolAttr('loft_build_crv_grp')
    BUILD_GRP = BoolAttr('build_grp')

    BUILD_CRV_GRP = BoolAttr('build_crv_grp')
    BUILD_SURF_GRP = BoolAttr('build_surf_grp')
    LOFTED_SURF_GRP = BoolAttr('lofted_surf_grp')
    UV_MSH_GRP = BoolAttr('uv_msh_grp')
    FFD = BoolAttr('ffd')

    # Additional settings only for limbs of type Eye
    EYE_USER_SETTINGS = (CARTOON_STYLE, HERGE_STYLE)

    FK_ORIENT_ANIM = BoolAttr('fk_orient_anim')
