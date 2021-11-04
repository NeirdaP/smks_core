from smks_core.utils.python import logging_tools
import maya.cmds as mc

LOGGER = logging_tools.get_smks_core_logger()


def profile_frame(buffer_size=100):
    """Run profiler on a single frame starting from current maya frame."""
    current_frame = mc.currentTime(q=True)
    next_frame = current_frame + 1
    if next_frame > mc.playbackOptions(q=True, max=True):
        next_frame = mc.playbackOptions(q=True, min=True)
    out_path = mc.file(q=True, exn=True).split('.')[0]
    version = mc.about(v=True).replace(' ', '')
    product = mc.about(p=True).replace(' ', '')
    out_file = '{}_{}_{}.{}.txt'.format(out_path, product, version, next_frame)
    mc.profiler(b=buffer_size)
    mc.profiler(r=True)
    mc.profiler(s=True)
    mc.currentTime(next_frame, e=True)
    mc.profiler(s=False)
    mc.profiler(o=out_file)
    LOGGER.info('Saved profile data to: {}'.format(out_file))
    mc.currentTime(current_frame, e=True)
