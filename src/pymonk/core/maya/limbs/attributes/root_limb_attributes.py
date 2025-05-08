from smks_core.src.maya.nodes.attributes.attribute_types import (BoolAttr,
                                                                 DoubleAttr,
                                                                 MultiAttr,
                                                                 StringAttr,
                                                                 Short2Attr)


class RootLimbAttribute:
    RIG_ROOT_GRP = BoolAttr('rig_root_grp')
    LIMBS_GRP = BoolAttr('limbs_grp')
    GLOBAL_SCALE_NULL = BoolAttr('global_scale_null')
    LEVEL_OF_DETAIL_GRP = BoolAttr('level_of_detail_grp')
    ALL_ANIM_SET = BoolAttr('all_anim_set')
    FIX_SKIN = BoolAttr('fix_skin')

    BACKGROUND_POS = Short2Attr('background_pos')

    BACKGROUND_SCALE = DoubleAttr('background_scale', min_value=0.1)

    ASSET_NAME = StringAttr('asset_name')
    BACKGROUND_PATH = StringAttr('background_path')
    DATA_DIRECTORY = StringAttr('data_directory')
    TASK_NAME = StringAttr('task_name')

    GLOBAL_GROUPS = MultiAttr('global_groups')
    GLOBAL_GUIDE_GRPS = MultiAttr('global_guide_grps')
    GLOBAL_MOD_GRPS = MultiAttr('global_mod_grps')

    LEFT_HANDED_SCALE_GRP = BoolAttr('left_handed_scale_grp')
