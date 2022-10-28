from .limb_tests import get_asset_root_return
from .limb_tests import root_is_unique

SPACE = ' ' * 4


def run_tests():
    tests_list = (
        get_asset_root_return,
        root_is_unique,
    )
    # print('Running {} tests:'.format(len(tests_list)))
    test_reports = []
    for test in tests_list:

        # print('{}Running {}...'.format(SPACE, test.__name__))
        try:
            test_result = test()
            test_reports.append((test.__name__, 'Ok', test_result))
        except Exception as e:
            test_reports.append((test.__name__, 'Error', str(e)))

    return test_reports

