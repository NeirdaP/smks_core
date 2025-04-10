from qtpy.QtWidgets import QGroupBox, QCheckBox, QGridLayout


class OptionGroupBox(QGroupBox):
    """DEPRECATED - Options from the old Actorize toolbox"""
    class Options:
        ADD_FLY = 'add_fly'
        ADD_MSH_GRP = 'add_msh_grp'
        ADD_RIG_ROOT_GRP = 'add_rig_root_grp'
        ADD_BAKE_OUTPUT_SET = 'add_bake_output_set'
        ADD_VRAY_ATTR = 'add_vray_attr'
        ADD_ANIM_GRP = 'add_anim_grp'
        RAISE_ERROR = 'raise_error'

    def __init__(self, *args, **kwargs):
        super().__init__('Options', *args, **kwargs)
        self.setLayout(QGridLayout())
        settings = (
            (self.Options.ADD_FLY, True),
            (self.Options.ADD_MSH_GRP, True),
            (self.Options.ADD_RIG_ROOT_GRP, True),
            (self.Options.ADD_BAKE_OUTPUT_SET, False),
            (self.Options.ADD_ANIM_GRP, True),
            (self.Options.RAISE_ERROR, True),
        )
        tooltips = {
            self.Options.ADD_FLY: 'Add a Fly controller as last '
                                  'controller.',
            self.Options.ADD_MSH_GRP: 'Add a group named \'msh_grp\' '
                                      '(recommended).',
            self.Options.ADD_RIG_ROOT_GRP: 'Add a rig_root_grp to be '
                                           'the top level parent of '
                                           'every other nodes ('
                                           'recommended).',
            self.Options.ADD_BAKE_OUTPUT_SET: 'Add a selection set '
                                              'named after the current '
                                              'asset.',
            self.Options.ADD_ANIM_GRP: 'Add a group named \'anim_grp\' '
                                       'to be the direct parent of the '
                                       'higher controller in the '
                                       'hierarchy',
            self.Options.RAISE_ERROR: 'Tick if you want to be '
                                      'informed of any error '
                                      'happening during actorize.'}
        self.check_boxes = {}
        row = 0
        col = 0
        for i, (label, state) in enumerate(settings):
            if not col and i > len(settings) * .5:
                col = 1
                row = 0
            check_box = QCheckBox(label)
            check_box.setChecked(state)
            check_box.setToolTip(tooltips.get(label))
            if label in (self.Options.ADD_VRAY_ATTR,):
                check_box.setEnabled(state)
            self.layout().addWidget(check_box, row, col)
            check_box.setEnabled(False)
            self.check_boxes[label] = check_box
            row += 1

    @property
    def add_fly(self):
        return self.check_boxes.get(self.Options.ADD_FLY).isChecked()

    @property
    def add_msh_grp(self):
        return self.check_boxes.get(self.Options.ADD_MSH_GRP).isChecked()

    @property
    def add_rig_root_grp(self):
        return self.check_boxes.get(self.Options.ADD_RIG_ROOT_GRP).isChecked()

    @property
    def add_bake_output_set(self):
        return self.check_boxes.get(
            self.Options.ADD_BAKE_OUTPUT_SET).isChecked()

    @property
    def add_anim_grp(self):
        return self.check_boxes.get(self.Options.ADD_ANIM_GRP).isChecked()

    @property
    def raise_error(self):
        return self.check_boxes.get(self.Options.RAISE_ERROR).isChecked()
