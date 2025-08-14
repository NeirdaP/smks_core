# Standard Libraries
from typing import Optional, Union

# Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe - Ayon
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError
from smks_core.src.pipe.ayon.utils import (AyonAsset, get_ayon_asset,
                                           get_ayon_asset_name)

# Core - Pipe - Exceptions
from smks_core.src.pipe.exceptions import UnidentifiedPipeAssetError

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError

# Core - Pipe - Utils
from smks_core.src.pipe.utils import get_kabaret_asset, get_kabaret_asset_name


def get_asset_from_pipe() -> Union[KabaretAsset, AyonAsset]:
    """
    Returns: Ayon asset instance, Kabaret asset instance, or None.

    Raises:
        UnidentifiedAssetError: if no asset can be identified either from
        Ayon or Kabaret.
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

    raise UnidentifiedPipeAssetError('Unable to identify an asset')


def get_asset_name_from_pipe() -> Optional[str]:
    """
    Returns:
        Asset name string.
    """
    LOGGER.info('Trying to get AyonAsset name...')
    try:
        asset_name = get_ayon_asset_name()
        if asset_name is None:
            LOGGER.info('No Ayon asset could be found.')
        else:
            return asset_name
    except ModuleNotFoundError as e:
        LOGGER.error(str(e))

    LOGGER.info('Trying to get Kabaret Asset name...')
    try:
        asset_name = get_kabaret_asset_name()
        if asset_name is None:
            LOGGER.info('No Kabaret asset could be found.')
        else:
            return asset_name
    except ModuleNotFoundError as e:
        LOGGER.error(str(e))

    return None


def get_bake_set_name_from_pipe():
    """
    TODO - Update with Ayon assets when available
    Returns:

    """
    pipe_asset = get_asset_from_pipe()
    selection_set_name = pipe_asset.get_bake_output_name()
    return selection_set_name
