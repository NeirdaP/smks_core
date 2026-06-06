# Maya
from maya import cmds

# Core - Utils

# Local Relative Imports
from .dag.utils import get_shapes_from_transform


def check_transform_has_no_shape(transform: str):
    """
    Make sure that transform has no shape left, and no children whatsoever.
    Args:
        transform: transform to check.

    Raises:
        AssertError: if transform has shapes or children of any kind.
    """
    # remaining_shapes = transform.getShapes()
    remaining_shapes = get_shapes_from_transform(transform)

    # relatives = transform.listRelatives(ad=True)
    relatives = cmds.listRelatives(transform, ad=True)

    assert not remaining_shapes, (
        f'temporary transform new_curve_transform {transform} '
        f'still has remaining shapes: {remaining_shapes}.')
    assert not relatives, (f'temporary transform new_curve_transform '
                           f'{transform} has unexpected '
                           f'relatives: {relatives}.')
