from smks_core.utils.maya import references


def remove_reference_shader_edits(
        ref_node, shape, attribute='instObjGroups', edit_type='connectAttr'):
    references.remove_reference_edits_of_type(
        ref_node, shape, attribute=attribute, edit_type=edit_type)
