from maya import cmds


def file_dialog(load: bool=False, starting_directory: str=None) -> str:
    """
    Open a Maya fileDialog2 to get a file path from user.
    Args:
        load: True for load/open mode, False for write/save mode.
        starting_directory: optional starting directory when opening dialog.

    Returns:
        file path
    """
    if starting_directory is None:
        starting_directory = ''
    return cmds.fileDialog2(fileFilter='Json Files (*.json);;All Files (*.*)',
                          dialogStyle=2, fileMode=load,
                          startingDirectory=starting_directory)


def get_user_text_input(label: str='text'):
    """
    Open a promptDialog to get a text input from user.
    Args:
        label:

    Returns:
        string output
    """
    class Button:
        OK = 'OK'
        CANCEL = 'Cancel'

    title = label.capitalize()
    message = f'Please enter a {label}:'
    result = cmds.promptDialog(title=title,
                               message=message,
                               button=[Button.OK, Button.CANCEL],
                               defaultButton=Button.OK,
                               cancelButton=Button.CANCEL,
                               dismissString=Button.CANCEL)

    if result == Button.OK:
        user_input = cmds.promptDialog(query=True, text=True)
        return user_input
    else:
        return None
