from smks_core.api.remap_dialog._facade import RemapFacade
from smks_core.src.exceptions import MissingInfluencesError
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.skinning_utils import import_skin_weights_on_item


def import_and_remap_skin_weights_on_item(skin_data_directory: str, item,
                                          ext: str):
    try:
        import_skin_weights_on_item(skin_data_directory, item, ext)
    except MissingInfluencesError as e:
        facade = RemapFacade(e)
        remap_dict = facade.remap_missing_influences()
        if not remap_dict:
            LOGGER.error(f'Expected a remap_dict for missing influences, '
                         f'got: {remap_dict}')
            return e
        import_skin_weights_on_item(skin_data_directory, item, ext,
                                    remap_dict=remap_dict)
