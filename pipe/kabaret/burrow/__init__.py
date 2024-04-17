from smks_core.pipe.kabaret.burrow.tasks import (get_current_task,
                                                 get_asset_from_task, )

FLOW = 'Burrow'
SUFFIX = f'({FLOW})...'
ERROR_MESSAGE = f'Not implemented for {FLOW}'


def get_asset(flow_shad_anim=None):
    """
    Return current asset instance based on either current_task if inside a
    maya task scene or from the optional flow_shad_anim argument.
    Note: flow_shad_anim is mandatory when outside Maya (e.g.: hook script)

    :param [flow_shad_anim]: flow_shad_anim instance, defaults to None
    :type [flow_shad_anim]: [FlowShadAnim] optional
    :return: Asset instance]
    :rtype: Asset
    """
    asset = None
    if flow_shad_anim is None:
        current_task = get_current_task()
        asset = get_asset_from_task(current_task)
    else:
        asset = get_asset_from_flow_shad_anim(flow_shad_anim)
    if asset is None:
        raise RuntimeError('Unable to get asset')

    return asset


def get_asset_from_flow_shad_anim(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    :param flow_shad_anim: (MayaAnimActor)
    :return:
    """
    # assert isinstance(flow_shad_anim, MayaAnimActor),
    asset = get_asset()
    return asset
