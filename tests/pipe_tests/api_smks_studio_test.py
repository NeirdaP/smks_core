

def test_smks_studio_api():
    from smks_core.api.smks_studio import (get_shaders_from_objects,
                                           get_shaders_assignations,
                                           assign_shader,
                                           assign_from_baked_assignations,
                                           get_shaders_from_shading_node,
                                           get_shading_group_from_shader,
                                           get_assigned_shaders,
                                           remove_all_anim_curves,
                                           create_default_camera,
                                           get_node_dimensions,
                                           get_available_attr_from_multi,
                                           ALL_AXES,
                                           get_children_shapes,
                                           dependencies_of,
                                           rig_cams,
                                           actorize,
                                           preset_curve,
                                           RigElements,
                                           DEFAULT_NAMING_CONVENTION,
                                           get_convention)
