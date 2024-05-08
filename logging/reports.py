from abc import ABC

from smks_core.logging import LOGGER, SPACE
from smks_core.python.list_tools import plural


class AbstractReport(ABC):
    def __init__(self, action: str):
        """
        This class generates reports for multiple actions to track successes
        and failures.

        How to use:
        1. Initialize an instance.
        2. Use `add_warning` to record a warning exception that occurred.
        3. Use `add_error` to record an error exception that occurred.
        4. Call `print_final_report` to print the report.
        """
        self._action = action
        self._successes = list()
        self._warnings = list()
        self.message_tail = ''

    @property
    def action(self):
        return self._action

    @property
    def successes(self):
        return self._successes

    @property
    def successes_count(self):
        return len(self._successes)

    @property
    def warnings(self):
        return self._warnings

    def add_success(self, message):
        self._successes.append(message)

    def add_warning(self, exception: Exception):
        self._warnings.append(exception)

    def get_action_report_name(self):
        action = self.action
        return action[:-1] if action.endswith('e') else action

    @staticmethod
    def print_record_element(record_type: list, type_label: str,
                             plural_suffix: str = 's'):
        """

        Args:
            record_type:
            type_label:
            plural_suffix: plural str suffix. Specify if any different from
            default 's'

        Returns:

        """
        amount = len(record_type)
        LOGGER.info(f'{amount} {type_label}{plural(amount, plural_suffix)} '
                    f'occurred:')
        for message in record_type:
            LOGGER.info('')
            LOGGER.info(f'{SPACE * 2}- {message}')

    def print_warnings(self):
        """
        Print warnings if any, and modify the message_tail attribute.
        Returns:

        """
        warnings = self.warnings
        if not warnings:
            return ''
        self.print_record_element(warnings, 'warning')
        return 'See script editor for more details.'

    def print_successes(self):
        self.print_record_element(self.successes, 'success',
                                  plural_suffix='es')

    def compute_message(self):
        action_report_name = self.get_action_report_name()
        successes_count = self.successes_count
        item_plural = f'item{plural(successes_count)}'
        if successes_count:
            prefix = f'Successfully {action_report_name}ed '
        else:
            prefix = f'Failed to {self.action} on '
        return f'{prefix}{successes_count} {item_plural}.{self.message_tail}'

    def print_final_report(self):
        """
        Print exceptions and then a short sentence to enumerate the success
        ratio over the length.
        """
        self.message_tail = self.print_warnings()

        message = self.compute_message()
        if self.successes_count:
            LOGGER.info(message)
        else:
            LOGGER.error(message)


class Report(AbstractReport):
    def __init__(self, action: str):
        """
        This class generates reports for multiple actions to track successes
        and failures.

        How to use:
        1. Initialize an instance.
        2. Use `add_warning` to record a warning exception that occurred.
        3. Use `add_error` to record an error exception that occurred.
        4. Call `print_final_report` to print the report.
        """
        super().__init__(action)
        self._errors = list()


    @property
    def errors(self):
        return self._errors

    def print_errors(self):
        self.print_record_element(self.errors, 'error')

    def print_final_report(self):
        """
        Print exceptions and then a short sentence to enumerate the success
        ratio over the length.
        """
        self.message_tail = self.print_warnings()
        self.print_errors()

        message = self.compute_message()
        if self.successes_count:
            LOGGER.info(message)
        else:
            LOGGER.error(message)


class MassSkinActionReport(AbstractReport):


    def __init__(self, length: int, action: str):
        """
        This class generates reports for multiple actions to track successes
        and failures.

        How to use:
        1. Initialize an instance with a total iteration count and an action
        name.
        2. Use `add_success` to record a successful action.
        3. Use `add_exception` to record an exception that occurred.
        4. Call `print_final_report` to print the report.

        Attributes:
            length (int): Total number of iterations.
            action (str): Name of the action.
        """
        super().__init__(action)
        self._length = length
        self._exceptions = list()

    def add_success(self, message):
        self._successes.append(message)

    def add_exception(self, item, file_path, message):
        self._exceptions.append((item, file_path, message))

    @property
    def length(self):
        return self._length

    @property
    def exceptions(self):
        return self._exceptions

    @property
    def exception_items(self):
        return [item for item, file_path in self.exceptions]

    @property
    def success_items(self):
        return [item for item, file_path in self.successes]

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

    def get_message_tail(self):
        """
        Print optional warnings if any and return a message to see script
        editor for more details, or an empty string if None.
        """
        if self.exceptions:
            self.print_exceptions()
            return 'See script editor for more details.'
        return ''
