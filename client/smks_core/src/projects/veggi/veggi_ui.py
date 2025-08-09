from qtpy import QtWidgets
from smks_core.src.projects.veggi import patch_veggi


class VeggiUi(QtWidgets.QWidget):
    def __init__(self):
        super(VeggiUi, self).__init__()
        layout = QtWidgets.QVBoxLayout()
        self.setLayout(layout)

        patch_button = QtWidgets.QPushButton('Patch Veggi')
        patch_button.clicked.connect(self.patch_button_clicked)
        layout.addWidget(patch_button)

        delete_useless_meshes_button = QtWidgets.QPushButton(
            'Delete Useless Meshes')
        delete_useless_meshes_button.clicked.connect(
            self.delete_useless_meshes_button_clicked)
        layout.addWidget(delete_useless_meshes_button)

    def patch_button_clicked(self):
        reload(patch_veggi)
        patch_veggi.patch_veggi()

    def delete_useless_meshes_button_clicked(self):
        reload(patch_veggi)
        character = patch_veggi.get_character()
        patch_veggi.patch_delete_useless_meshes(character)
