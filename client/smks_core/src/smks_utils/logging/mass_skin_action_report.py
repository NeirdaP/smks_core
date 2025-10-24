from smks_core.src.smks_utils.logging._abstract_report import AbstractReport
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.linguistics import plural


class MassSkinActionReport(AbstractReport):


    def __init__(self, action: str, item_type='geometry', max_count: int=None):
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
            action (str): Name of the action.
            max_count (int): Total number of iterations.
        """
        super().__init__(action, max_count=max_count)

    @property
    def success_items(self):
        return [item for item, file_path in self.successes]

    def add_exception(self, item, file_path, message):
        self._exceptions.append((item, file_path, message))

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
