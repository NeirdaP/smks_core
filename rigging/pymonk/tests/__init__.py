import traceback
from . import pymel_limb_tests
from . import limb_tests

SPACE = ' ' * 4


def run_tests():
    tests_list = (
        pymel_limb_tests.get_asset_root_return,
        pymel_limb_tests.root_is_unique,
        pymel_limb_tests.root_has_increment,
        limb_tests.get_root_limb_return,
        limb_tests.root_limb_side,
        limb_tests.root_limb_naming_convention,
    )
    print('Running {} tests:'.format(len(tests_list)))
    test_reports = []
    for test in tests_list:

        print('{}Running {}...'.format(SPACE, test.__name__))
        try:
            test_result = test()
            test_reports.append((test.__name__, 'Ok', test_result))
        except Exception as e:
            traceback.print_exc()
            test_reports.append((test.__name__, 'Error', str(e)))

    return test_reports
