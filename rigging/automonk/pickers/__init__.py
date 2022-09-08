from maya import cmds
import os

PICKERS = {
    'body': 'Body_PIKR',
    'facial': 'Face_PIKR'
}


def import_picker(tab):
    # path = os.path.join(
    #     'L:', os.path.sep, 'RIGBANK', 'automonk', 'abx_picker',
    #     '{}_picker.ma'.format(tab))
    module_path = os.path.abspath(__file__)
    dir_path = os.path.dirname(module_path)
    path = os.path.join(dir_path, '{}_picker.ma'.format(tab))
    print(('path: {}'.format(path)))
    imported_nodes = cmds.file(
        path,
        i=True,
        type="mayaAscii",
        ignoreVersion=True,
        mergeNamespacesOnClash=False,
        rpr='new',
        returnNewNodes=True
    )
    cmds.parent(imported_nodes, 'autoMonk_system_grp')
    return imported_nodes


def import_body_picker():
    return import_picker('body')


def import_facial_picker():
    return import_picker('facial')


def import_pickers():
    imported_nodes = []
    for tab in list(PICKERS.keys()):
        imported_nodes.extend(import_picker(tab))
    return imported_nodes


def delete_pickers():
    """Delete pickers"""
    cmds.delete(list(PICKERS.values()))


def update_pickers():
    """Delete and Reimport pickers"""
    delete_pickers()
    import_pickers()
