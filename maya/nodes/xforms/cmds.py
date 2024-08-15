from maya import cmds as mc

from smks_core.maya.nodes.xforms.enums import MayaXform

TRANSFORM_TYPES = (MayaXform.TRANSFORM, MayaXform.JOINT)


def get_item_position(item):
    if len(mc.ls(item, fl=True)) != 1:
        raise RuntimeError('Please provide only a single item')
    return mc.xform(item, q=True, ws=True, t=True)


def update_matrix_position(origin_matrix, new_position):
    assert len(new_position) == 3, f'Expected a 3 dimensional vector position,'\
                                   f' got: {new_position} of type: ' \
                                   f'{type(new_position)}.'
    length = len(origin_matrix)
    assert length == 16, f'Expected a 16 components matrix, got: {length}.'

    output_matrix = list(origin_matrix)
    output_matrix[12:15] = new_position

    length = len(output_matrix)
    assert length == 16, f'Invalid output_matrix size: {length}.'
    return output_matrix
