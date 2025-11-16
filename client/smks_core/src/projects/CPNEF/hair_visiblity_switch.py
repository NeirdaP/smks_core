import traceback
from smks_core.src.smks_utils.logging import LOGGER


try:
    import maya.cmds
    from smks_core.src.pymel.core.nodes.attributes.utils import \
        create_switch_attribute

    inputs = []
    prefix = 'mod:Hair'
    suffixes = ('msh', 'geo')
    attribute_name = 'visibility'
    asset = get_scene_info('asset')
    LOGGER.info(f'asset: {asset}')

    for suffix in suffixes:
        hair_pattern = f'{prefix}{asset}_{suffix}.{attribute_name}'
        items = maya.cmds.ls(hair_pattern)
        if not items:
            raise RuntimeError(f'Unable to find Hair named {hair_pattern}')
        if len(items) > 1:
            raise RuntimeError(
                'More than one object matches pattern: {}'.format(
                    hair_pattern))
        inputs.append(items[0])

    labels = ['Anim', 'Render']

    create_switch_attribute(master_item='VALID_ActorBase_setup:spine_05_ctrl',
                            attr_name='hair_switch', inputs=inputs,
                            labels=labels)
except Exception:
    traceback.print_exc()
