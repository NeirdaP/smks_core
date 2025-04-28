def get_common_limb_settings(limbs):
    limbs_dicts = [_.get_user_settings_attributes_dict() for _ in limbs]

    common_settings_dict = {}
    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key] = set()  # add keys to dict

    for i, limb_dict in enumerate(limbs_dicts):
        for key, value in limb_dict.items():
            common_settings_dict[key].add(value)  # add value
    return common_settings_dict
