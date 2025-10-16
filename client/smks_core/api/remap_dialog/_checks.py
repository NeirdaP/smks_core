from smks_core.src.exceptions import InvalidRemapDictError
from smks_core.src.headless.linguistics.english.tools import print_list
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER


def remap_dict_is_valid(remap_dict, missing_influences):
    LOGGER.info('Checking if remap_dict is valid...')
    valid = all([_ in remap_dict.keys() for _ in missing_influences])
    LOGGER.info(f'{get_(1)}valid: {valid}')
    if not valid:
        missing_mapping = [_ for _ in missing_influences
                           if _ not in remap_dict.keys()]
        print_list(missing_mapping, 'missing_mapping')
        raise InvalidRemapDictError(f'{len(missing_mapping)} '
                                    f'missing_influences are not mapped in '
                                    f'remap_dict. See script editor for more '
                                    f'detail.')
