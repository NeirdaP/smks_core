from pymel.core.nodetypes import BlendMatrix


def add_target_to_blend_matrix_node(blend: BlendMatrix) -> int:
    """
    Add a new target entry to the blendMatrix node to allow connection.
    Achieves the same result as clicking on the 'Add New Item' button from
    the Maya Attribute Editor.
    Args:
        blend: BlendMatrix

    Returns:
        New added index
    """
    # Get the existing array indices to figure out what the next index is:
    existing_indices = blend.target.get(mi=True)
    if existing_indices:
        next_idx = max(existing_indices) + 1
    else:
        next_idx = 0

    # Read an attribute on the element to cause it to be created.
    blend.target[next_idx].targetMatrix.get()
    return next_idx
