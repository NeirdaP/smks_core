import pymel.core as pm


def file_dialog(load=False, starting_directory=''):
    """
    Open a Maya fileDialog2 to get a file path from user.
    :param load: True for load/open mode, False for write/save mode.
    :type load: bool
    :param starting_directory: optional starting directory when opening dialog.
    :type starting_directory: str
    :return: file path
    :rtype: str
    """
    return pm.fileDialog2(fileFilter='Json Files (*.json);;All Files (*.*)',
                          dialogStyle=2, fileMode=load,
                          startingDirectory=starting_directory)
