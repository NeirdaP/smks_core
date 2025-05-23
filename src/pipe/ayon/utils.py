from smks_core.src.pipe.ayon.exceptions import NoAyonAssetError


class AyonAsset:
    name = 'FakeAyonAsset'


def get_ayon_asset() -> AyonAsset:
    raise NoAyonAssetError('Please implement this function.')
