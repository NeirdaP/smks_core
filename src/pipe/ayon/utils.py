from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError


class AyonAsset:
    name = 'FakeAyonAsset'


def get_ayon_asset() -> AyonAsset:
    LOGGER.info('Getting Kabaret asset...')
    asset = AyonAsset()
    if asset.name == 'FakeAyonAsset':
        raise NoAyonAssetError('Please implement this function.')
    return asset


def get_ayon_asset_name():
    return get_ayon_asset().name
