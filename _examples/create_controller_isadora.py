from maya import cmds


def create_ctrl(side, ctrl_name):
    """
    Create a new controller
    :param side: desired controller side
    :type side: str
    :param ctrl_name: desired controller name
    :type ctrl_name: str
    :return: newly created controller transform name
    :rtype: str
    """
    print(f'Creating a new controller with side \'{side}\' and name'
          f' \'{ctrl_name}\'...')
    ctrl = None
    return ctrl


def create_grp(side, grp_name):
    """
    Create a new group
    :param side: desired group name
    :type side: str
    :param grp_name: desired group name
    :type grp_name: str
    :return: newly created group transform name
    :rtype: str
    """
    print(f'Creating a new group with side \'{side}\' and name \''
          f'{grp_name}\'...')
    grp = None
    return grp


class ControlGenerator(object):
    def __init__(self):
        self.ui_window = cmds.window(title="Control Generator UI",
                                     widthHeight=(350, 100))
        cmds.columnLayout(adjustableColumn=True)

        cmds.rowColumnLayout(numberOfColumns=4,
                             columnWidth=[(1, 75), (2, 75), (3, 75), (4, 84)],
                             adjustableColumn=True)

        title_ctrl_side = cmds.text(label='Select a prefix')
        self.left_box = cmds.checkBox(label='Left', align='right')
        self.right_box = cmds.checkBox(label='Right', align='center')
        cmds.checkBox(label='None', align='left')
        cmds.setParent('..')

        cmds.rowColumnLayout(numberOfColumns=2, columnWidth=[(1, 10), (2, 210)],
                             adjustableColumn=True)

        title_ctrl_name = cmds.text(label='Give your control a name:')
        self.ctrl_name_field = cmds.textField()
        cmds.setParent('..')

        cmds.columnLayout(adjustableColumn=True)

        cmds.button(label='Create Control', command=self._create_ctrl)
        cmds.button(label='Add Offset Group to selection',
                    command=self._create_grp)

    @property
    def ctrl_name(self):
        ctrl_name = cmds.textField(self.ctrl_name_field, query=True, text=True)
        if not ctrl_name:
            result = cmds.promptDialog(title='Hold on!',
                                       message='The control needs a name in '
                                               ' order to be created.',
                                       button=['CONTINUE', 'STOP'],
                                       cancelButton='STOP',
                                       dismissString='CONTINUE')

            text = cmds.promptDialog(query=True, text=True)
            print(result + ': ' + text)

            # EXECUTE button
            if result == 'STOP' and cmds.window(self.ui_window, exists=True):
                cmds.warning('The process has been aborted due to missing name.')
                cmds.deleteUI(self.ui_window)

            if result == 'CONTINUE':
                return text

    def show(self):
        cmds.showWindow(self.ui_window)

    def _create_ctrl(self, *args, **kwargs):
        """
        internal controller creation callback
        :return: controller transform name
        :rtype: str
        """
        print(f'*args: {args}')
        print(f'*kwargs: {kwargs}')
        is_left_checked = cmds.checkBox(self.left_box, query=True, value=True)
        is_right_checked = cmds.checkBox(self.right_box, query=True, value=True)

        if is_left_checked:
            side = 'L_'
        elif is_right_checked:
            side = 'R_'
        else:
            side = ''

        return create_ctrl(side=side, ctrl_name=self.ctrl_name)

    def _create_grp(self):
        """
        internal group creation callback
        :return: group transform name
        :rtype: str
        """
        return create_grp()


ui = ControlGenerator()
ui.show()
