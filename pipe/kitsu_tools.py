import gazu



ID_ARGS = "supaservice@supamonks.com", "supamonk09,"


def get_kitsu_asset(project_name, asset_name):
    gazu.set_host("https://supamonks.cg-wire.com/api")
    gazu.log_in(*ID_ARGS)
    project = gazu.project.get_project_by_name(project_name)
    asset = gazu.asset.get_asset_by_name(project, asset_name)
    print(asset)
    return asset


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
    gazu.asset.get_asset.clear_cache()
    # gazu.casting.get_asset_casting.clear_cache()
