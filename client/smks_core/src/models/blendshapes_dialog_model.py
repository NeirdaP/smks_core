class BlendShapesDialogModel:
    def __init__(self):
        print('BlendShapesDialogModel')
        self.selected_items = []
        self.selected_item = ''
        self.bs_nodes = []

        self.remote_bs_node = ''
        self.remote_bs_grp = ''
        self.base_item = ''
        self.remote_item = ''
        self.remote_factor = 0.1
        self.extract_weight_values = [1]
        self.preserve_current_weights = 0
