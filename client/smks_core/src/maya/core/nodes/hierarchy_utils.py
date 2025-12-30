# Maya
from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Local
from .lock_utils import ensure_nodes_are_unlocked, restore_node_lock_states


def parent_locked_transforms(transforms: list[str]):
    cmds.select(clear=True)
    amount = len(transforms)
    if amount < 2:
        raise ValueError('Expected at least two transform nodes to parent, '
                         f'got {amount}: {transforms}')
    node_lock_states = ensure_nodes_are_unlocked(transforms)
    LOGGER.info(f"parenting {transforms=}...")

    input_amount = len(transforms)
    scene_nodes = cmds.ls(transforms)
    scene_amount = len(scene_nodes)
    if scene_amount > input_amount:
        raise ValueError(f"Expected {input_amount} nodes ({transforms}), got: "
                         f"{scene_amount} ({scene_nodes}).")
    cmds.parent(transforms)
    restore_node_lock_states(node_lock_states)
