from smks_core.src.exceptions import NoSkinClusterError
from smks_core.src.qt.dialogs.confirm_dialog import RoundedConfirmDialog


def warn_user_for_non_skinned_items(non_skinned, items):
    message = 'not deformed by any skinCluster.'
    if len(items) == len(non_skinned):
        if len(items) == 1:
            raise NoSkinClusterError(f'\'{items[0]}\' is {message}')
        else:
            raise NoSkinClusterError(f'items are {message}')

    message = f'{message}\nDo you want to ignore'
    if len(items) > 1:
        message = f'{len(non_skinned)}/{len(items)} items are ' \
                  f'{message} then?'
    else:
        message = f'\'{items[0]}\' is {message} it?'
    confirm_dialog = RoundedConfirmDialog(message)
    if not confirm_dialog.exec_():
        raise RuntimeError('Operation cancelled. :)')
