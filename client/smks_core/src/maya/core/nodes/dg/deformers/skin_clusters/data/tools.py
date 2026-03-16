import os

from maya import cmds

from smks_core.src.maya.core.file_utils import get_maya_path
from smks_core.src.pipe import SKIN_DATA_EXT
from smks_core.src.smks_utils.files import write_json_file


def remap_skin_data(adict, k, suffix='', degree=0, max_value=0):
    """
    :return: remapped skin data dict
    :rtype: dict
    """
    cmds.progressWindow(
        edit=True,
        status='Reading Skin Data\'s degree {}'.format(degree),
        maxValue=max_value + len(adict))

    for key in list(adict.keys()):
        value = adict.get(key)
        if key == k:
            # replaced_value = value.replace(*remap)
            replaced_value = f'{value}{suffix}'
            adict[key] = replaced_value
        elif isinstance(value, dict):
            remap_skin_data(
                value, k, suffix=suffix, degree=degree + 1,
                max_value=max_value + len(value))

        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    remap_skin_data(
                        item, k, suffix=suffix, degree=degree + 1,
                        max_value=max_value + len(item))
        cmds.progressWindow(edit=True,
                          progress=cmds.progressWindow(q=True, progress=True) + 1)


def remap_influences_into_new_file(skin_cluster_data, file_path,
                                   ext=SKIN_DATA_EXT):
    """
    remap given skin_cluster_data and save them into a new file.
    Args:
        skin_cluster_data dict:
        file_path str:
        ext ext:

    Returns:

    """
    dirname = os.path.dirname(file_path)
    dirname = get_maya_path(dirname)

    basename = os.path.basename(file_path)
    if SKIN_DATA_EXT != ext:
        raise RuntimeError(f'Expected a file extension of type '
                           f'\'{ext}\', got \'{SKIN_DATA_EXT}\'.')

    basename = basename.replace(f'.{SKIN_DATA_EXT}',
                                f'_remaped.{SKIN_DATA_EXT}')

    cmds.progressWindow(title='Remapping Skin Data...', progress=0,
                      status=f'Reading Skin Data\'s degree {0}',
                      maxValue=len(skin_cluster_data),
                      isInterruptable=False)

    length_before_remap = len(skin_cluster_data)
    remap_skin_data(skin_cluster_data, 'source', suffix='_glm')
    length_after_remap = len(skin_cluster_data)
    assert length_after_remap == length_before_remap, ('Remape seems to have '
                                                       'changed the skin '
                                                       'data\'s length.')
    cmds.progressWindow(endProgress=1)

    # add a 'remapped' suffix to the file name to save it to a different
    # location
    remapped_file_path = os.path.join(dirname, basename)

    write_json_file(skin_cluster_data, remapped_file_path,
                    progress_callback=False)
