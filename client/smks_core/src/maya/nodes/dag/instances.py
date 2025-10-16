# Standard Libraries
from typing import Tuple, List

# Maya
from maya import cmds

# Core - Linguistics
from smks_core.src.headless.linguistics.english.tools import print_list


def clean_extra_shape_instances(shape_instance: str, parent_to_keep: str):
    """
    Cleans extra shape instances that are not parented to given parent_to_keep
    Warning: if provided parent_to_keep does not exist, all shape instances
    will be deleted.
    Args:
        shape_instance: shape instance name
        parent_to_keep: transform name

    Returns:

    """
    print(f'Cleaning extra shape instances named {shape_instance} that '
          f'are not parented to: {parent_to_keep}...')
    dag_paths = cmds.ls(f'*|{shape_instance}', long=True)
    print_list(dag_paths, 'dag_paths')
    print(f'parent_to_keep: {parent_to_keep}')
    for _ in dag_paths:
        parent = cmds.listRelatives(_, p=True)[0]
        print(f'parent: {parent}')
        if parent == parent_to_keep:
            print(f'Skipping: {_}')
        else:
            print(f'Deleting: {_}')
            cmds.parent(_, s=True, rm=True)


def clean_rabbid_shape_instances():
    """
    Function used on Rabbids rig to remove all extra shapes from the rig and
    pass the Ayon validators (cbid raises errors when several instances
    share the same id).
    Returns:

    """
    rr_sides: str = 'LR'  # side naming convention from ubi soft raving rabbids
    sided_settings: List[Tuple] = [('legSwitch', 'hip'), ('armSwitch', 'clav')]

    for side in rr_sides:
        for shape_instance_core_name, core_parent_to_keep in sided_settings:
            shape_instance_name = f'c_{shape_instance_core_name}_{side}'
            parent_to_keep = f'c_{core_parent_to_keep}_{side}'
            clean_extra_shape_instances(shape_instance_name, parent_to_keep)

    settings = [('neckSwitch', 'neck'), ('spineSwitch1', 'cog')]
    for shape_instance_core_name, core_parent_to_keep in settings:
        shape_instance_name = f'c_{shape_instance_core_name}'
        parent_to_keep = f'c_{core_parent_to_keep}'
        clean_extra_shape_instances(shape_instance_name, parent_to_keep)
