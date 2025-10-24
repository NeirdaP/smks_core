from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.logging.indent import Indent
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION, SUPAMONKS_NAMING_CONVENTION)


def test_default_naming_convention(naming_convention=DEFAULT_NAMING_CONVENTION,
                                   indent=0):

    ind = Indent(indent)
    LOGGER.info('Testing {} Naming Convention'.format(naming_convention.name))

    successes = []
    fails = []

    tests = [
        ('position', 'controller', 'center', '', 'c_position_anim'),
        ('traj', 'controller', 'center', '', 'c_traj_anim'),
        ('fly', 'controller', 'center', '', 'c_fly_anim'),
        ('root', 'controller', 'center', '', 'c_root_anim'),
        ('spine', 'controller', 'center', '1', 'c_spine_1_anim'),

    ]
    for runned, (core_name, item_type, side, extra_part, expected) in \
            enumerate(tests):
        test = '\'{}\', \'{}\', \'{}\', \'{}\''.format(
            core_name, item_type, side, extra_part)
        try:
            LOGGER.info('{}Testing:'.format(ind.nt(1)))
            LOGGER.info('{} core_name: {}'.format(ind.nt(2), core_name))
            LOGGER.info('{} item_type: {}'.format(ind.nt(2), item_type))
            LOGGER.info('{} side: {}'.format(ind.nt(2), side))
            LOGGER.info('{} extra_part: {}'.format(ind.nt(2), extra_part))
            LOGGER.info('{} expected: {}'.format(ind.nt(2), expected))

            result = naming_convention.get_name(
                core_name, item_type, side=side, extra_part=extra_part)

            LOGGER.info('{}returned: {}'.format(ind.nt(1), result))
            if result == expected:
                successes.append([test, expected])
            else:
                fails.append([test, expected])

        except Exception as e:
            fails.append([test, str(e)])
            LOGGER.error('{}!! {} !!'.format(ind.nt(1), e))

    LOGGER.info('')
    LOGGER.info('tests Ended with {}/{} successes and {} fails'.format(
        len(successes), runned + 1, len(fails)))

    if successes:
        LOGGER.info('')
        LOGGER.info('Following tests succeeded:')
        for success in successes:
            LOGGER.info('{}{} returned {}'.format(ind.nt(1), *success))
    if fails:
        LOGGER.info('')
        LOGGER.error('Following tests failed:')
        for fail in fails:
            LOGGER.error('{}{} raised {}'.format(ind.nt(1), *fail))


def run():
    test_default_naming_convention(DEFAULT_NAMING_CONVENTION)
    test_default_naming_convention(SUPAMONKS_NAMING_CONVENTION)
