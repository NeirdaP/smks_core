from smks_core.tests._maya_fixtures import maya_scene


def test_get_task_data_directory(maya_scene):
    import os
    from smks_core.pipe.directories import get_task_data_directory
    root_path = os.path.join('C:', os.path.sep)
    task_data_directory = get_task_data_directory(root_path, 'Rig')
    expected = 'C:\\Rig'
    assert task_data_directory == expected, (f'Expected {expected}, got: '
                                             f'{task_data_directory}.')


def test_get_typed_data_directory(maya_scene):
    import os
    from smks_core.pipe.directories import get_typed_data_directory
    root_path = os.path.join('C:', os.path.sep)
    typed_data_directory = get_typed_data_directory(root_path, 'Rig', 'skin')
    expected = 'C:\\Rig\\skin'
    assert typed_data_directory == expected, (f'Expected {expected}, got: '
                                              f'{typed_data_directory}.')


def test_get_item_skin_file_path_from_root(maya_scene):
    import os
    from smks_core.pipe.directories import (get_typed_data_directory,
                                            get_item_skin_file_path_from_root)
    root_path = os.path.join('C:', os.path.sep)
    task_name = 'Rig'
    data_type = 'skin'
    item = 'bob'
    typed_data_directory = get_typed_data_directory(root_path, task_name,
                                                    data_type)
    item_skin_file_path = get_item_skin_file_path_from_root(
        typed_data_directory, item, ext='xml')
    expected = 'C:\\Rig\\skin\\bob\\001.xml'
    assert item_skin_file_path == expected, (f'Expected {expected}, got: '
                                              f'{item_skin_file_path}.')
