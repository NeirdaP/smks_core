import gazu

import pymonk.tests.conftest
from smks_core.src.pipe.kitsu import Id, KitsuKey
from smks_core.src.projects import JobsDataKey


def authenticate(login=Id.LOGIN, password=Id.PASSWORD):
    """
    Perform authentication on online kitsu host
    """
    gazu.set_host("https://supamonks.cg-wire.com/api")
    gazu.log_in(login, password)

    # if not gazu.client.host_is_up():
    #     raise ConnectionError('Could not log in to Kitsu.')

def authenticate_local(login=Id.LOGIN, password=Id.PASSWORD):
    """
    Perform authentication on local kitsu host
    """
    gazu.set_host("https://kitsu.supamonks.com/api")
    gazu.log_in(login, password)


def get_all_projects():
    return gazu.project.all_projects()


def clear_cache():
    pymonk.tests.conftest.asset.get_asset.clear_cache()


def get_all_episodes(project_dict):
    return gazu.shot.all_episodes_for_project(project_dict)


def get_shots_from_episode(episode):
    return gazu.shot.all_shots_for_episode(episode)


def get_assets_from_shot(shot):
    return pymonk.tests.conftest.asset.all_assets_for_shot(shot)


def get_all_assets(project):
    return pymonk.tests.conftest.asset.all_assets_for_project(project)


def get_episode_name(episode):
    return episode[KitsuKey.NAME]


def get_kitsu_project(project_name: str):
    return gazu.project.get_project_by_name(project_name)


def get_kitsu_asset(project_name: str, asset_name: str):
    project = get_kitsu_project(project_name)
    asset = pymonk.tests.conftest.asset.get_asset_by_name(project, asset_name)
    return asset


def get_asset_id(project_name: str, asset_name: str):
    project = get_kitsu_project(project_name)
    return pymonk.tests.conftest.asset.get_asset_by_name(project, asset_name)[KitsuKey.ID]


def get_asset_casting(project_name: str, asset_name: str) -> list:
    """

    Args:
        project_name: name of a kitsu project
        asset_name: name of a kitsu asset

    Returns:
        List of all sub asset names that appear in given
        project_name.asset_name's casting.
    """
    asset_dict = get_kitsu_asset(project_name, asset_name)
    casting_dict = gazu.casting.get_asset_casting(asset_dict)
    # return tuple([name for name, _id in casting_dict])
    casting = []
    for cast in casting_dict:
        for i in range(cast.get(JobsDataKey.NB_OCCURENCES, 1)):
            asset_name = cast[KitsuKey.ASSET_NAME]
            casting.append(asset_name)
    return casting


# def get_kitsu_asset_casting_from_kabaret(asset):
#     from smks_core.pipe.kabaret.burrow.assets import (
#         get_kitsu_asset_casting_from_kabaret, get_asset)
#     if not isinstance(asset, dict):
#         asset = get_asset(asset)
#     casting = []
#     for casted in get_kitsu_asset_casting_from_kabaret(asset):
#         for i in range(casted.get("nb_occurences", 1)):
#             casting.append((casted["asset_name"], casted["asset_id"]))
#     return casting


def clear_kitsu_cache():
    pymonk.tests.conftest.asset.get_asset.clear_cache()
    # gazu.casting.get_asset_casting.clear_cache()
