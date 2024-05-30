from smks_core.logging import LOGGER
import maya.cmds as mc



def profile_frame(buffer_size=100):
    """Run profiler on a single frame starting from current maya frame."""
    current_frame = mc.currentTime(q=True)
    next_frame = current_frame + 1
    if next_frame > mc.playbackOptions(q=True, max=True):
        next_frame = mc.playbackOptions(q=True, min=True)
    out_path = mc.file(q=True, exn=True).split('.')[0]
    version = mc.about(v=True).replace(' ', '')
    product = mc.about(p=True).replace(' ', '')
    out_file = f'{out_path}_{product}_{version}.{next_frame}.txt'
    mc.profiler(b=buffer_size)
    mc.profiler(r=True)
    mc.profiler(s=True)
    mc.currentTime(next_frame, e=True)
    mc.profiler(s=False)
    mc.profiler(o=out_file)
    LOGGER.info(f'Saved profile data to: {out_file}')
    mc.currentTime(current_frame, e=True)
