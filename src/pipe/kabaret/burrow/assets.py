from smks_core.src.logging import LOGGER
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_asset_from_task)
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError
from smks_core.src.pipe.kitsu.tools import clear_kitsu_cache


def get_facial_path_from_asset(asset):

    task = asset.get_task_of_type(FacialTask)
    if task:
        return task.get_default_work().get_direct_read_path()
    raise RuntimeError("No Facial Task !")


def get_asset_type_name(asset) -> str:
    return asset.ASSET_TYPE


def get_asset_type(asset):
    """
    Return the given asset's object type
    """
    asset_type = type(asset)
    return asset_type


def get_asset_tags(asset):
    """

    Args:
        asset (Asset): asset instance

    Returns (list): list of tags

    """
    tags_str = asset.tags.get()
    LOGGER.info(f'tags_str: {tags_str}')
    tags = tags_str.split(',')
    LOGGER.info(f'tags: {tags}')
    return tags


def get_asset_name(asset):
    """
    Return a string of the given asset's name
    """
    if asset is None:
        raise NoKabaretAssetError('Expected ')
    asset_name = asset.name()
    return asset_name

def get_kabaret_context():
    from smks_studio.flow.common.dcc_scripts.maya.process.startup import (
        _SESSION)
    return _SESSION.kabaret_context

def get_production_tracker_client_from_kabaret_context():
    """
    DEPRECATED - Using smks_core.pipe.kitsu.controller.KitsuController instead.
    Returns:

    """
    context = get_kabaret_context()
    return context.root().project().production_tracker_client()


def get_assets_from_burrow_production_tracker_client() -> dict:
    """
    DEPRECATED - Using smks_core.pipe.kitsu.controller.KitsuController instead.
    Get the production_tracker_client instance from kabaret_context, and ask
    it to return the list of assets.
    Returns:
        list of assets
    """
    prod_tracker = get_production_tracker_client_from_kabaret_context()
    clear_kitsu_cache()
    return prod_tracker.get_assets()


def get_asset_casting_from_burrow_production_tracker_client(
        asset_name: str) -> tuple:
    """
    DEPRECATED - Using smks_core.pipe.kitsu.controller.KitsuController instead.
    Get KitsuAsset casting data, from Burrow's ProductionTrackerClient object.
    Args:
        asset_name (str): name of the asset you need casting from

    Returns (tuple):
        casting
    """
    try:
        clear_kitsu_cache()
        prod_tracker = get_production_tracker_client_from_kabaret_context()
        asset_id = prod_tracker.find_asset_id(asset_name)
        full_casting = prod_tracker.get_asset_casting(asset_id)
        return tuple([name for name, _id in full_casting])
    except Exception as e:
        LOGGER.error(str(e))
        raise ValueError(f'Unable to get casting from asset_name: '
                         f'{asset_name}.')


def get_bake_output_name(asset):
    return asset.get_bake_output_set_name()


def get_asset(flow_shad_anim=None):
    """
    Return current asset instance based on either current_task if inside a
    maya task scene or from the optional flow_shad_anim argument.
    Note: flow_shad_anim is mandatory when outside Maya (e.g.: hook script)

    Args:
        flow_shad_anim: flow_shad_anim instance, defaults to None (optional)

    Returns:
        Asset instance
    """
    asset = None
    if flow_shad_anim is None:
        current_task = get_current_burrow_task()
        return get_asset_from_task(current_task)
    else:
        return get_asset_from_flow_shad_anim(flow_shad_anim)


def get_asset_from_flow_shad_anim(flow_shad_anim):
    """
    Return current asset from Kabaret flow_shad_anim instance.
    :param flow_shad_anim: (MayaAnimActor)
    :return:
    """
    # assert isinstance(flow_shad_anim, MayaAnimActor),
    # asset = flow_shad_anim.asset()
    asset = flow_shad_anim.get_entity()
    LOGGER.info(f'asset : {asset}')
    return asset
