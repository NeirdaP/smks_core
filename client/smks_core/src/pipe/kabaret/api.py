# Standard Libraries
from pathlib import Path
from typing import Optional

# Core - Logging
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.enums import TaskType
from smks_core.src.pipe.kabaret.burrow.directories import \
    get_best_burrow_asset_data_directory
from smks_core.src.pipe.kabaret.burrow.exceptions import NoBurrowTaskError
from smks_core.src.pipe.kabaret.burrow.projects import (
    get_burrow_project_from_task, get_burrow_project_name)

# Core - Pipe - Kabaret
from smks_core.src.pipe.kabaret.burrow.tasks.get import (
    get_current_burrow_task, get_asset_from_task, get_task_name_from_burrow)
from smks_core.src.pipe.kabaret.common import KabaretAsset
from smks_core.src.pipe.kabaret.constants import (ANIMBANK_DIRECTORY,
                                                  LIBRARIES_DIRECTORY,
                                                  COMMON_RESOURCES)
from smks_core.src.pipe.kabaret.exceptions import (NoKabaretTaskError,
                                                   NoKabaretAssetError)


def get_kabaret_project():
    current_task = get_current_burrow_task()
    return get_burrow_project_from_task(current_task)


def get_kabaret_project_name():
    project = get_kabaret_project()
    return get_burrow_project_name(project)


def get_kabaret_asset() -> KabaretAsset:
    try:
        LOGGER.info('Trying to get Kabaret asset...')
        burrow_task = get_current_burrow_task()
        LOGGER.info(f'burrow_task: {burrow_task}')
        asset = get_asset_from_task(burrow_task)
        LOGGER.info(f'asset: {asset}')
    except NoBurrowTaskError as e:
        LOGGER.warning(str(e))
        raise NoKabaretAssetError('Unable to get any Kabaret Asset from pipe.')
    return asset


def get_kabaret_asset_name() -> Optional[str]:
    asset = get_kabaret_asset()
    LOGGER.info(f'asset: {asset}')
    if asset is None:
        return None
    asset_name = asset.name()
    LOGGER.info(f'asset_name: {asset_name}')
    return asset_name


def get_kabaret_task_name() -> str:
    current_task = get_current_burrow_task()
    return get_task_name_from_burrow(current_task)


def get_best_kabaret_asset_data_directory():
    try:
        burrow_task = get_current_burrow_task()
    except NoBurrowTaskError as e:
        raise NoKabaretTaskError(str(e))
    return get_best_burrow_asset_data_directory(burrow_task)


def get_kabaret_project_anim_bank_directory():
    try:
        burrow_task = get_current_burrow_task()
    except NoBurrowTaskError as e:
        raise NoKabaretTaskError(str(e))

    asset = get_asset_from_task(burrow_task)
    return Path(asset.path(),
                COMMON_RESOURCES, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)
