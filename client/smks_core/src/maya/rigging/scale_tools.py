import maya.cmds
from smks_core.src.smks_utils.logging import LOGGER


def get_scale_from_frames(vertex, ref_frame, scaled_frame, center_item):

    center_pos = maya.cmds.xform(center_item, q=True, ws=True, t=True)

    ref_pos = []
    for frame in (ref_frame, scaled_frame):
        maya.cmds.currentTime(frame)
        world_pos = maya.cmds.xform(vertex, q=True, ws=True, t=True)
        local_pos = [a - b for a, b in zip(world_pos, center_pos)]
        LOGGER.debug('local_{}_pos: {}'.format(frame, local_pos))
        if not ref_pos:
            ref_pos = list(local_pos)
        else:
            scales = [float(a) / float(b) for a, b in zip(local_pos, ref_pos)]
            LOGGER.debug('scales: {}'.format(scales))
            scale_sum = 0
            for s in scales:
                scale_sum += s
            mean = float(scale_sum) / len(scales)
            LOGGER.debug('mean: {}'.format(mean))
            return scales
