import maya.cmds as mc
import logging


def create_3_points_plane(items):
    """create a polyplane from 3 given items."""

    # items = mc.ls(sl=True, fl=True)
    if not items:
        raise RuntimeError('Please provide 3 items.')
    if len(items) != 3:
        raise RuntimeError('Please provide 3 items.')

    for i, item in enumerate(items):
        if i == 0:
            matrix = mc.xform(item, q=True, ws=True, matrix=True)
            plane_tr, plane_shape = mc.polyPlane(sx=1, sy=1)
            mc.polyMergeVertex(
                '{}.vtx[2:3]'.format(plane_tr), alwaysMergeTwoVertices=True)
            mc.xform(plane_tr, ws=True, matrix=matrix)

        pos = mc.xform(item, q=True, ws=True, t=True)

        vertex = '{}.vtx[{}]'.format(plane_tr, i)
        mc.xform(vertex, ws=True, t=pos)

        logging.info('{}: {}'.format(item, pos))
