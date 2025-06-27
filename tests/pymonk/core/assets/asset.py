from smks_core.tests.pymonk._fixtures import asset


def test_asset(asset):
    from smks_core.src.pymonk.core.assets.asset import Asset
    assert isinstance(asset, Asset), (f'Expected an asset of type Asset, '
                                      f'got: {asset} of type: {type(asset)}.')
