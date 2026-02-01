ITEM_TYPES = (('objectSet', 'out_objectSet.png'),
              ('nurbsCurve', 'out_nurbsCurve.png'),
              ('mesh', 'pickGeometryObj.png'), ('lattice', 'out_lattice.png'),
              ('locator', 'out_locator.png'), ('joint', 'out_joint.png'),)


class SelectionDialogModel():
    def __init__(self):
        self.selected_object_type = []
        self.found_items = []
        self.full_scene = False
