import gazu


ID_ARGS = "supaservice@supamonks.com", "supamonk09,"


def get_kitsu_asset(project, asset_name):
    gazu.set_host("https://supamonks.cg-wire.com/api")
    gazu.log_in(*ID_ARGS)
    asset = gazu.asset.get_asset_by_name(project, asset_name)
    print(asset)
    return asset
