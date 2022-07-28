from smks_core.utils.maya import selection
from smks_core.logging import LOGGER, SPACE
from smks_core.rigging import model_loc


def get_selected_eye_locs():
    """
    Get Selected Eye Locs

    :return: list of selected pymel Transforms [pm.Transform, pm.Transform]
    :rtype: list
    """
    eye_locs = []
    selected_items = selection.get_selected_transforms()
    LOGGER.info('selected_items: {}'.format(selected_items))

    model_locs = model_loc.list_model_locs()
    LOGGER.info('model_locs: {}'.format(model_locs))
    eye_locs = [_ for _ in model_locs if _ in selected_items]
    LOGGER.info(
        'Found {} eye_locs from {} selected_items and {} model_locs'.format(
            len(eye_locs), len(selected_items), len(model_locs)))

    LOGGER.info('eye_locs: {}'.format(eye_locs))
    for eye_loc in eye_locs:
        LOGGER.info('{}- {}'.format(SPACE, eye_loc, type(eye_loc)))
    return eye_locs
