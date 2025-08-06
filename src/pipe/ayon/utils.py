from typing import Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError


class AyonAsset:
    name = 'FakeAyonAsset'


def get_ayon_asset() -> AyonAsset:
    LOGGER.info('Getting Ayon asset...')
    asset = AyonAsset()
    if asset is None or asset.name == 'FakeAyonAsset':
        raise NoAyonAssetError('Please implement this function.')
    return asset


def get_ayon_asset_name() -> Optional[str]:
    try:
        return get_ayon_asset().name
    except NoAyonAssetError as e:
        LOGGER.info(str(e))
        return None
