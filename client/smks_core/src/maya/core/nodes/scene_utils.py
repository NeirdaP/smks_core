from maya import cmds, mel

from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform


def ensure_node_exists(node_name: str):
    """
    Args:
        node_name: name of the node to check.

    Raises:
        ValueError: if node does not exist in the scene.
    """
    if not cmds.objExists(node_name):
        raise ValueError(f'Node {node_name} does not exist.')


def ensure_unique_node_name(node_name: str):
    """
    Args:
        node_name:

    Raises:
        ValueError: if given node name has homonyms
    """
    homonyms = cmds.ls(node_name)
    amount = len(homonyms)
    if amount > 1:
        raise ValueError(f'Expected only one node named: {node_name} got '
                         f'{amount}: {homonyms}')


def delete_unused_nodes():
    mel.eval('MLdeleteUnused;')
    return 0


def get_all_anim_controllers_name() -> list[str]:
    return cmds.ls('*_anim', type=[MayaXform.TRANSFORM.value,
                                   MayaXform.JOINT.value])
