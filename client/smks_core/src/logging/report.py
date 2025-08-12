from smks_core.src.logging._abstract_report import AbstractReport
from smks_core.src.logging.singletons import LOGGER


class Report(AbstractReport):
    def __init__(self, action: str, item_type: str, max_count=None):
        """
        This class generates reports for multiple actions to track successes
        and failures.

        How to use:
        1. Initialize an instance.
        2. Use `add_warning` to record a warning exception that occurred.
        3. Use `add_error` to record an error exception that occurred.
        4. Call `print_final_report` to print the report.
        """
        super().__init__(action, item_type=item_type, max_count=max_count)

    def print_final_report(self, warnings=True):
        """
        Print exceptions and then a short sentence to enumerate the success
        ratio over the length.
        """
        if warnings:
            self._message_tail = self.print_warnings()
            self.print_exceptions()

        message = self.compute_message()
        if self.successes_count:
            LOGGER.info(message)
        else:
            LOGGER.error(message)
