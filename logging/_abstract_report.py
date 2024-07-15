from abc import ABC

from smks_core.logging import LOGGER, SPACE
from smks_core.python.lists import plural


class AbstractReport(ABC):
    def __init__(self, action: str, item_type='item', max_count=None):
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
        self._item_type = item_type
        self._max_count = max_count

        self._successes = list()
        self._warnings = list()
        self._exceptions = list()

        self._message_tail = ''

    @property
    def action(self):
        return self._action

    @property
    def item_type(self):
        return self._item_type

    @property
    def max_count(self):
        if self._max_count:
            return self._max_count
        else:
            return self.successes_count + self.exceptions_count

    @property
    def successes(self):
        return self._successes

    @property
    def successes_count(self):
        return len(self._successes)

    @property
    def warnings(self):
        return self._warnings

    @property
    def tail(self):
        return self._message_tail

    @property
    def _plural(self):
        return plural(self.max_count)

    @property
    def outcome(self) -> str:
        """'Successfully skinned'"""
        if self.successes_count:
            action_report_name = self.get_action_report_name()
            return f'Successfully {action_report_name}ed '
        else:
            return f'Failed to {self.action} on '

    @property
    def ratio(self) -> str:
        """'9' or '9/14' if self.max_count is not None"""
        successes = f'{self.successes_count}'
        if self.max_count:
            return f'{successes}/{self.max_count}'
        else:
            return successes

    @property
    def item(self) -> str:
        """'item' or 'items'"""
        return f'{self.item_type}{self._plural}'

    @property
    def exceptions(self):
        return self._exceptions

    @property
    def exceptions_count(self):
        return len(self._exceptions)

    @property
    def exception_items(self):
        return [item for item, file_path in self.exceptions]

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

    def add_exception(self, exception):
        self._exceptions.append(exception)

    def print_exceptions(self):
        amount = len(self.exceptions)
        LOGGER.info(f'{amount} exception{plural(amount)} occurred:')
        for exception in self.exceptions:
            LOGGER.info(f'{type(exception)}{exception}')

    def compute_message(self):
        return f'{self.outcome}{self.ratio} {self.item}.{self.tail}'

    def print_final_report(self, warnings=True):
        """
        Print exceptions and then a short sentence to enumerate the success
        ratio over the length.
        """
        if warnings:
            self._message_tail = self.print_warnings()

        message = self.compute_message()
        if self.successes_count:
            LOGGER.info(message)
        else:
            LOGGER.error(message)
