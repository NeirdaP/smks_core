from smks_core.logging import LOGGER, SPACE
from smks_core.python.list_tools import plural


class MassSkinActionReport(object):


    def __init__(self, length: int, action: str):
        """
        This class generates reports for multiple actions to track successes and
        failures.

        How to use:
        1. Initialize an instance with a total iteration count and an action name.
        2. Use `add_success` to record a successful action.
        3. Use `add_exception` to record an exception that occurred.
        4. Call `print_final_report` to print the report.

        Attributes:
            length (int): Total number of iterations.
            action (str): Name of the action.
        """
        self._length = length
        self._action = action
        self._successes = list()
        self._exceptions = list()

    def add_success(self, item, file_path):
        self._successes.append((item, file_path))

    def add_exception(self, item, file_path, message):
        self._exceptions.append((item, file_path, message))

    @property
    def length(self):
        return self._length

    @property
    def action(self):
        return self._action

    @property
    def exceptions(self):
        return self._exceptions

    @property
    def successes(self):
        return self._successes

    @property
    def exception_items(self):
        return [item for item, file_path in self.exceptions]

    @property
    def success_items(self):
        return [item for item, file_path in self.successes]

    @property
    def success_count(self):
        return len(self._successes)

    @property
    def exception_count(self):
        return len(self._exceptions)

    @property
    def plural(self):
        return plural(self.length)

    def print_exceptions(self):
        amount = len(self.exceptions)
        LOGGER.info(f'{amount} exception{plural(amount)} occurred:')
        for item, file_path, message in self.exceptions:
            LOGGER.info('')
            LOGGER.info(f'{SPACE}- item: {item}')
            LOGGER.info(f'{SPACE * 2}file_path: {file_path}')
            LOGGER.info(f'{SPACE * 2}message: {message}')

    def get_action_report_name(self):
        action = self.action
        return action[:-1] if action.endswith('e') else action

    def print_final_report(self):
        """
        Print exceptions and then a short sentence to enumerate the success
        ratio over the length.
        """
        message_tail = ''
        if self.exceptions:
            self.print_exceptions()
            message_tail = 'See script editor for more details.'
        action_report_name = self.get_action_report_name()

        if self.success_count:
            LOGGER.info(f'Successfully {action_report_name}ed '
                       f'{self.success_count}/{self.length} item{self.plural}.'
                        f' {message_tail}')
        else:
            LOGGER.error(f'Failed to {self.action} on {self.length} '
                         f'item{self.plural}. {message_tail}')
