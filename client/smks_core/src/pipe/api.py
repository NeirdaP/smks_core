# Standard Libraries
from typing import Optional, Union

# Logging
from smks_core.src.logging.singletons import LOGGER

# Core - Pipe - Ayon
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError
from smks_core.src.pipe.ayon.api import (AyonAsset, get_ayon_asset,
                                         get_ayon_asset_name,
                                         get_ayon_project_name,
                                         get_task_name_from_ayon)
from smks_core.src.pipe.enums import TaskType

# Core - Pipe - Exceptions
from smks_core.src.pipe.exceptions import (NoPipeAssetError,
                                           NoPipeAssetNameError,
                                           NoPipeProjectNameError,
                                           NoPipeTaskError)

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.api import (get_kabaret_asset,
                                            get_kabaret_asset_name,
                                            get_kabaret_project_name,
                                            get_kabaret_task_name)
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.pipe.kabaret.exceptions import NoKabaretAssetError


def get_project_name_from_pipe() -> str:
    """

    Returns:

    Raises:
        NoPipeProjectNameError: if no project name could be identified either
        from Ayon or Kabaret (Burrow)
    """
    try:
        return get_kabaret_project_name()
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get project name from: '
                       'smks_core.pipe.kabaret.burrow package.')

    try:
        return get_ayon_project_name()
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get project name from: '
                       'smks_core.pipe.ayon.utils.get_ayon_project_name')

    raise NoPipeProjectNameError('Unable to retrive any project name either '
                                 'from Ayon or Kabaret (Burrow).')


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

    raise NoPipeAssetError('Unable to identify any asset from pipe.')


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

    raise NoPipeAssetNameError('Unable to identify any asset name from pipe.')


def get_bake_set_name_from_pipe():
    """
    TODO - Update with Ayon assets when available
    Returns:

    """
    pipe_asset = get_asset_from_pipe()
    selection_set_name = pipe_asset.get_bake_output_name()
    return selection_set_name


def get_task_type_from_pipe() -> TaskType:
    """

    Returns:

    Raises:
        NoPipeTaskError: if no PipeTask could be identified from either
        Ayon ot Kabaret (Burrow).

    """
    try:
        task_name = get_task_name_from_ayon()
        return TaskType(task_name)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.src.pipe.ayon.utils using '
                       'get_task_name_from_ayon() function.')

    try:
        task_name = get_kabaret_task_name()
        return TaskType(task_name)
    except Exception as e:
        LOGGER.error(str(e))
        LOGGER.warning('Unable to get task name from '
                       'smks_core.src.pipe.kabaret.burrow.tasts.get using '
                       'get_task_name_from_burrow() function.')

    raise NoPipeTaskError('Unable to get a task type either from Ayon or '
                          'Kabaret (Burrow).')
