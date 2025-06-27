from typing import Optional, Union

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError
from smks_core.src.pipe.ayon.utils import AyonAsset, get_ayon_asset
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError
from smks_core.src.pipe.utils import get_kabaret_asset


def get_asset() -> Optional[Union[KabaretAsset, AyonAsset]]:
    """
    Returns: Ayon asset instance, Kabaret asset instance, or None.
    """
    try:
        return get_ayon_asset()
    except NoAyonAssetError as e:
        LOGGER.warning(str(e))
        LOGGER.info('No Ayon asset could be found.')

    try:
        return get_kabaret_asset()
    except NoKabaretAssetError as e:
        LOGGER.warning(str(e))
        LOGGER.info('No Kabaret asset could be found.')

    return None


def get_asset_name() -> Optional[str]:
    asset = get_asset()
    if not asset:
        return None
    return asset.name
