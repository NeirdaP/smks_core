from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
import maya.cmds as mc


def distribute_joints(items):
    for item in items:
        LOGGER.debug(item)
        item_short = item.split('|')[-1]
        min_u, max_u = mc.getAttr('{}.minMaxRangeU'.format(item))[0]
        LOGGER.debug('{}- u_range: [{}, {}]'.format(SPACE, min_u, max_u))
        u_spans = mc.getAttr('{}.spansU'.format(item))
        LOGGER.debug('{}- u_spans: {}'.format(SPACE, u_spans))

        min_v, max_v = mc.getAttr('{}.minMaxRangeV'.format(item))[0]
        LOGGER.debug('{}- v_range: [{}, {}]'.format(SPACE, min_v, max_v))
        v_spans = mc.getAttr('{}.spansV'.format(item))
        LOGGER.debug('{}- v_spans: {}'.format(SPACE, v_spans))

        joints = []
        u_span_size = float(max_u - min_u) / u_spans
        u_offset = u_span_size * .5
        v_span_size = float(max_v - min_v) / v_spans
        v_offset = v_span_size * .5
        for us in range(u_spans):
            u_val = us * u_span_size + u_offset
            for vs in range(v_spans):
                v_val = vs * v_span_size + v_offset

                base_name = '{}_{}_{}'.format(item_short, us, vs)
                point_on_surf_info = mc.createNode(
                    'pointOnSurfaceInfo',
                    n='_'.join([base_name, 'pt_on_surf_info']))
                mc.connectAttr(
                    '.'.join([item, 'worldSpace[0]']),
                    '.'.join([point_on_surf_info, 'inputSurface']))

                mc.setAttr('{}.parameterU'.format(point_on_surf_info), u_val)
                mc.setAttr('{}.parameterV'.format(point_on_surf_info), v_val)
                # pos = mc.getAttr('{}.position'.format(point_on_surf_info))[0]
                # LOGGER.debug('{}- pos: {}'.format(SPACE * 2, pos))
                mc.select(clear=True)
                joint = mc.joint(n='_'.join([base_name, 'skin']), radius=0.1)
                LOGGER.debug('{}- joint: {}'.format(SPACE * 3, joint))
                mc.connectAttr(
                    '{}.position'.format(point_on_surf_info),
                    '.'.join([joint, 'translate']))

                normal_constraint_node = mc.normalConstraint(
                    item, joint, aimVector=(1, 0, 0), upVector=(0, 1, 0))[0]
                mc.connectAttr(
                    '{}.tangentU'.format(point_on_surf_info),
                    '.'.join([normal_constraint_node, 'worldUpVector']))

                joints.append(joint)


def split_surface(item, param, val):
    print('- item: {}'.format(item))
    print('{}param: {}'.format(SPACE, param))
    print('{}val: {}'.format(SPACE, val))
    mc.insertKnotSurface(
        '{}.{}[{}]'.format(item, param, val), ch=1, nk=1, add=1, ib=0, rpo=1)
