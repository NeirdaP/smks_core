from smks_core.src.logging.singletons import LOGGER
from maya import cmds

from smks_core.src.python.file_paths.getters import get_user_temp_directory


def profile_frame(buffer_size=100):
    """Run profiler on a single frame starting from current maya frame."""
    current_frame = cmds.currentTime(q=True)
    next_frame = current_frame + 1
    if next_frame > cmds.playbackOptions(q=True, max=True):
        next_frame = cmds.playbackOptions(q=True, min=True)
    # out_path = cmds.file(q=True, exn=True).split('.')[0]
    temp_directory = get_user_temp_directory()
    version = cmds.about(v=True).replace(' ', '')
    product = cmds.about(p=True).replace(' ', '')
    out_file = f'{temp_directory}_{product}_{version}.{next_frame}.txt'
    cmds.profiler(b=buffer_size)
    cmds.profiler(r=True)
    cmds.profiler(s=True)
    cmds.currentTime(next_frame, e=True)
    cmds.profiler(s=False)
    cmds.profiler(o=out_file)
    LOGGER.info(f'Saved profile data to: {out_file}')
    cmds.currentTime(current_frame, e=True)
