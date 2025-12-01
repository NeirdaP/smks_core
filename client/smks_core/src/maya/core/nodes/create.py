# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.python import check_type

# Local Relative Imports
from .dag.shapes.enums import MayaShapeType
from .node_types import check_maya_type
from .utils import ensure_name_is_dry
from .xforms.enums import MayaXform


def check_names_are_dry(dry_node_names: list[str]):
    for dry_node_name in dry_node_names:
        ensure_name_is_dry(dry_node_name)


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


def delete_tmp_transform(tmp_transform_name: str):
    check_type(tmp_transform_name, str, 'tmp_transform_name')
    cmds.select(clear=True)
    cmds.delete(tmp_transform_name)


def get_shapes_from_transform(transform: str) -> list[str]:
    LOGGER.info(f'Getting shapes from: {transform=}...')
    return cmds.listRelatives(transform, c=True, shapes=True)


def parent_shapes_to_transform(shapes: list[str], transform: str) -> list[str]:
    check_maya_type(transform, [MayaXform.TRANSFORM, MayaXform.JOINT])
    for shape in shapes:
        check_maya_type(shape, list(MayaShapeType))

    # Check
    previous_shapes = cmds.listRelatives(transform, s=True, c=True)
    if previous_shapes:
        amount = len(previous_shapes)
        LOGGER.info(f'{transform=} currently has: {amount} shapes: '
                    f'{previous_shapes=}')

    cmds.select(clear=True)
    LOGGER.info(f'Parenting {shapes=} to {transform=}...')
    return cmds.parent(shapes, transform, relative=True, s=True)
