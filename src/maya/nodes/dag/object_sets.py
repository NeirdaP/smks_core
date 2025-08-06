# standard libraries
from typing import List

# Maya commands
from maya import cmds


def add_items_to_object_set(items: List[str], set_name: str):

    if cmds.objExists(set_name):
        cmds.sets(set_name, edit=True, addElement=items)
    else:
        cmds.sets(items, name=set_name)
