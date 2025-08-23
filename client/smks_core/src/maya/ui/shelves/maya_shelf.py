from abc import abstractmethod

from maya import cmds


def _null(*args):
    pass


class MayaShelf:
    """
    A simple class to build shelves in maya. Since the build method is empty,
    it should be extended by the derived class to build the necessary shelf
    elements.
    By default, it creates an empty shelf called `CustomShelf`.
    """
    _name = 'CustomShelf'
    _icon_path = ('C:\\Work\\scripts\\smks_core\\client\\smks_core\\src'
                  '\\resources\\icons\\generic\\')

    def __init__(self):

        self.label_background = (0, 0, 0, 0)
        self.label_colour = (.9, .9, .9)

        self._clean_old_shelf()
        cmds.setParent(self.name)
        self.build()

    @property
    def name(self):
        return self._name

    @property
    def icon_path(self):
        return self._icon_path

    @abstractmethod
    def build(self):
        """
        This method should be overwritten in derived classes to actually build
        the shelf elements. Otherwise, nothing is added to the shelf.
        """
        ...

    def add_button(self, label: str, icon="commandButton.png", command=_null,
                   double_command=_null):
        """
        Adds a shelf button with the specified label, command, double click
        command and image.
        Args:
            label:
            icon:
            command:
            double_command:
        """
        cmds.setParent(self.name)
        if icon:
            icon = self.icon_path + icon
        cmds.shelfButton(width=37, height=37, image=icon, l=label,
                         command=command, dcc=double_command,
                         imageOverlayLabel=label,
                         olb=self.label_background, olc=self.label_colour)

    def add_menu_item(self, parent, label, command=_null, icon=None):
        """
        Adds a shelf button with the specified label, command, double click
        command and image.
        Args:
            parent:
            label:
            command:
            icon:
        """
        if icon is None:
            icon = ''
        elif icon:
            icon = self.icon_path + icon
        return cmds.menuItem(p=parent, l=label, c=command, i=icon)

    def add_sub_menu(self, parent, label, icon=None):
        """
        Adds a sub menu item with the specified label and icon to the specified
        parent popup menu.
        Args:
            parent:
            label:
            icon:
        """
        if icon:
            icon = self.icon_path + icon
        return cmds.menuItem(p=parent, l=label, i=icon, subMenu=1)

    def _clean_old_shelf(self):
        """
        Checks if the shelf exists:
        - empty it if it does
        - create it if it does not
        """
        if cmds.shelfLayout(self.name, ex=1):
            if cmds.shelfLayout(self.name, q=1, ca=1):
                for each in cmds.shelfLayout(self.name, q=1, ca=1):
                    cmds.deleteUI(each)
        else:
            cmds.shelfLayout(self.name, p='ShelfLayout')
