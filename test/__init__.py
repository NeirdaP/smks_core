import traceback
from smks_core.logging import LOGGER, SPACE


class AbstractTest(object):

    def __init__(self, tests=[]):
        super(AbstractTest, self).__init__()
        self.tests = tests

    def run(self):
        # ind = Indent(indent)
        exceptions = []

        successes = []
        fails = []
        for runned, test in enumerate(self.tests):
            try:
                LOGGER.info('Testing {}() ...'.format(test.func_name))
                result = test()
                LOGGER.info('{}returned: {}'.format(SPACE, result))
                successes.append([test.func_name, result])
            except Exception as e:
                traceback.print_exc()
                fails.append([test.func_name, str(e)])
                LOGGER.error('{}!! {} !!'.format(SPACE, e))

            except Exception as e:
                exceptions.append(e)

        LOGGER.info('')
        report = (
            'test_facial_scene Ended with {} successes and {} fails out of {} '
            'runned tests.'.format(len(successes), len(fails), (runned + 1)))
        LOGGER.info(report)

        successes_message = ''
        if successes:
            LOGGER.info('')
            LOGGER.info('Following Functions succeeded:')
            for test_func, success in successes:
                LOGGER.info('{}{} returned: \"{}\"'.format(
                    SPACE, test_func, success))
                successes_message += '- {}\n'.format(success)

        if fails:
            LOGGER.info('')
            LOGGER.error('Following Functions failed:')

            message = '{}\n\n'.format(report)
            for test_func, error in fails:
                LOGGER.error('{} raised: \"{}\"'.format(test_func, error))
                message += '- {}\n'.format(error)

            raise RuntimeError(message)
        return successes_message
