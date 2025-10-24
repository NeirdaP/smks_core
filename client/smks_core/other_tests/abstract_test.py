import traceback

from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER


class AbstractTest(object):

    def __init__(self, tests=[]):
        super().__init__()
        self.tests = tests
        self.successes = []
        self.fails = []
        self.runned = 0

    @staticmethod
    def get_message(list_attribute, state):
        """
        Return a message from given list_attribute
        :param list_attribute: either self.successes or self.fails
        """
        message = ''
        LOGGER.info('')
        LOGGER.info('Following tests {}:'.format(state))
        for test_func, result in list_attribute:
            LOGGER.info('{}{} returned: \"{}\"'.format(
                SPACE, test_func, result))
            message += '- {}\n'.format(result)
        return message

    def get_report(self):
        LOGGER.info('')
        report = (
            '{} Ended with {} successes and {} fails out of {} '
            'runned tests.'.format(
                self.__class__,
                len(self.successes),
                len(self.fails),
                self.runned))
        LOGGER.info(report)

        if self.successes:
            successes_message = self.get_message(self.successes, 'succeeded')

        if self.fails:
            fails_message = self.get_message(self.fails, 'failed')
            raise RuntimeError(fails_message)
        return successes_message

    def run(self):
        for runned, test in enumerate(self.tests):
            try:
                self.runned += 1
                LOGGER.info('Testing {}() ...'.format(test.__name__))
                result = test()
                LOGGER.info('{}returned: {}'.format(SPACE, result))
                self.successes.append([test.__name__, result])
            except Exception as e:
                traceback.print_exc()
                self.fails.append([test.__name__, str(e)])
                LOGGER.error('{}!! {} !!'.format(SPACE, e))
        self.get_report()
