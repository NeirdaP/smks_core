from smks_core.src.maya.core.references_utils import \
    remove_reference_edits_of_type


def remove_reference_shader_edits(ref_node, shape, attribute='instObjGroups',
                                  edit_type='connectAttr'):
    remove_reference_edits_of_type(ref_node, shape, attribute=attribute,
                                   edit_type=edit_type)
