import maya.cmds as cmds


def get_user_text_input(label='text'):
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
