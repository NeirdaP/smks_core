import gazu


ID_ARGS = "supaservice@supamonks.com", "supamonk09,"


def get_kitsu_asset(project_name, asset_name):
    gazu.set_host("https://supamonks.cg-wire.com/api")
    gazu.log_in(*ID_ARGS)
    project = gazu.project.get_project_by_name(project_name)
    asset = gazu.asset.get_asset_by_name(project, asset_name)
    print(asset)
    return asset
