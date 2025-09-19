from pathlib import Path
from typing import Optional

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.pipe.ayon.common import AyonAsset
from smks_core.src.pipe.ayon.constants import (LIBRARIES_DIRECTORY,
                                               ANIMBANK_DIRECTORY)
from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError
from smks_core.src.pipe.constants import PYMONK_DATA_DIR, SKINNING_DATA_DIR
from smks_core.src.pipe.enums import DataType


def get_ayon_asset() -> AyonAsset:
    print('Getting Ayon asset...')
    asset = AyonAsset()
    if asset is None or asset.name == 'FakeAyonAsset':
        raise NoAyonAssetError('Please implement this function.')
    return asset


def retrieve_ayon_asset_name() -> Optional[str]:
    # try:
    #     return get_ayon_asset().name
    # except NoAyonAssetError as e:
    #     LOGGER.info(str(e))
    #     return None

    from ayon_core.pipeline.context_tools import get_current_context
    from ayon_api import get_folder_by_path

    current_context = get_current_context()

    return get_folder_by_path(
            folder_path=current_context['folder_path'],
            project_name=current_context['project_name'])['name']


def retrieve_ayon_project_name() -> str:
    from ayon_core.pipeline.context_tools import get_current_project_name
    return get_current_project_name()


def get_ayon_project_directory():
    """
    Get Template data and resolve work directory template.
    """
    LOGGER.debug('Getting asset data directory from Ayon...')
    from pathlib import Path
    import ayon_api
    from ayon_core.pipeline import (get_current_context)

    # Get Current Context
    context = get_current_context()
    project_name = context["project_name"]

    # Get Entities
    project_entity = ayon_api.get_project(project_name)

    project_root = project_entity['config']['roots']['work']['windows']
    return Path(project_root, project_name)


def retrieve_ayon_project_anim_bank_directory():
    project_directory = get_ayon_project_directory()
    return Path(project_directory, LIBRARIES_DIRECTORY, ANIMBANK_DIRECTORY)


def get_ayon_task_name() -> str:
    from ayon_core.pipeline import get_current_context

    # Get Current Context
    context = get_current_context()
    return context["task_name"]


def get_ayon_asset_task_pymonk_data_directory():
    task_file_path = _resolve_task_file_path()
    return Path(task_file_path, PYMONK_DATA_DIR)


def get_ayon_pymonk_asset_structure_data_directory():
    asset_data_directory = get_ayon_asset_task_pymonk_data_directory()
    return Path(asset_data_directory, DataType.ASSET_STRUCTURE.value)


def get_ayon_pymonk_asset_guides_matrix_directory():
    asset_data_directory = get_ayon_asset_task_pymonk_data_directory()
    return Path(asset_data_directory, DataType.GUIDES.value)


def get_ayon_pymonk_asset_guide_joints_shape_directory():
    asset_data_directory = get_ayon_asset_task_pymonk_data_directory()
    return Path(asset_data_directory, DataType.GUIDE_JOINTS_SHAPE.value)


def get_ayon_pymonk_asset_anim_shape_directory():
    asset_data_directory = get_ayon_asset_task_pymonk_data_directory()
    return Path(asset_data_directory, DataType.ANIMS_SHAPE.value)

def get_ayon_asset_task_data_directory():
    task_file_path = _resolve_task_file_path()
    return Path(task_file_path, SKINNING_DATA_DIR)

def get_ayon_asset_task_skinning_data_directory():
    task_file_path = _resolve_task_file_path()
    return Path(task_file_path, SKINNING_DATA_DIR)
# endregion


# Private Functions
def _resolve_task_file_path() -> Path:
    """
    Get Template data and resolve work directory template.
    """
    import ayon_api
    from ayon_core.pipeline import (get_current_context,
                                    get_current_host_name)
    from ayon_core.pipeline.workfile import get_workdir

    # Get Current Context
    context = get_current_context()
    project_name = context["project_name"]
    folder_path = context["folder_path"]
    task_name = context["task_name"]

    # Get Entities
    project_entity = ayon_api.get_project(project_name)
    folder_entity = ayon_api.get_folder_by_path(project_name, folder_path)
    task_entity = ayon_api.get_task_by_name(project_name, folder_entity["id"],
                                            task_name)
    host_name = get_current_host_name()
    return Path(get_workdir(project_entity, folder_entity, task_entity,
                            host_name))


def _get_task_file_path_breakdown():
    """
    Get Template data and resolve work directory template.
    """
    import ayon_api
    from ayon_core.pipeline import (Anatomy, get_current_context,
                                    get_current_host_name, )
    from ayon_core.pipeline.template_data import get_template_data
    from ayon_core.lib import StringTemplate

    # Get Current Context
    host_name = get_current_host_name()
    context = get_current_context()
    project_name = context["project_name"]
    folder_path = context["folder_path"]
    task_name = context["task_name"]

    # Get Entities
    project_entity = ayon_api.get_project(project_name)
    folder_entity = ayon_api.get_folder_by_path(project_name, folder_path)
    task_entity = ayon_api.get_task_by_name(project_name, folder_entity["id"],
            task_name)

    # Get Template Data
    template_data = get_template_data(project_entity, folder_entity,
            task_entity, host_name)

    # Add Roots to template data
    anatomy = Anatomy(project_name, project_entity=project_entity)
    template_data["root"] = anatomy.roots

    # Resolve Path
    work_dir = anatomy.templates["work"]["default"]["directory"]
    work_dir = StringTemplate.format_template(work_dir, template_data)
    print(work_dir)
# endregion
