import pymel.core as pm


def file_dialog(load=False, default_path=''):
    """
    Open a Maya fileDialog2 to get a file path from user.
    :param load: True for load/open mode, False for write/save mode.
    :type load: bool
    :param default_path: optional starting directory when opening dialog.
    :type default_path: str
    :return: file path
    :rtype: str
    """
    return pm.fileDialog2(
        fileFilter='Json Files (*.json);;All Files (*.*)', dialogStyle=2,
        fileMode=load, startingDirectory=default_path)
