"""Rig Fk Chain Module."""
# Pymel
import pymel.core as pm

# Core
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.dag.hierarchy import add_null


def add_remote_skin_connect_nulls(joints):
    for joint in joints:
        LOGGER.info(f'Creating connected null for joint: {joint}')
        connected_null = add_null(joint, extra_part='connected',
                                  ignore_connected_attrs=True)
        LOGGER.info(f'connected_null: {connected_null}')

        LOGGER.info(f'Getting anim_null_name from joint: {joint}...')
        connected_null_name = connected_null.nodeName()
        anim_null_name = connected_null_name.replace('_skin_', '_anim_')
        LOGGER.info(f'anim_null_name: {anim_null_name}')
        assert anim_null_name != connected_null_name, (
            f'Expected a different name for anim_null_name and '
            f'connected_null_name, got: {anim_null_name} '
            f'({connected_null_name}).')
        anim_nulls = pm.ls(anim_null_name)
        amount = len(anim_nulls)
        assert amount == 1, (f'Expected only one matching anim_null, '
                             f'got {amount}: {anim_nulls}')
        anim_null = anim_nulls[0]
        pm.connectAttr(anim_null.t, connected_null.t)
        pm.connectAttr(anim_null.r, connected_null.r)
        pm.connectAttr(anim_null.s, connected_null.s)
