import os
import datetime

import pymel.core as pm

from smks_core.logging import LOGGER


class ProgressWindowController(object):

    def __init__(self):
        super(ProgressWindowController, self).__init__()
        self.version = self._get_version()
        if __name__ == '__main__':
            LOGGER.info('{} version: {}'.format(self.file_name, self.version))
        self.progress = 0

    @property
    def file_path(self):
        return __file__

    @property
    def file_name(self):
        return __name__.split('.')[-1]

    def init_progress(self):
        self.progress = 0
        pm.progressWindow(
            title=self.file_name.capitalize(),
            progress=self.progress, isInterruptable=True, maxValue=100)

    def _get_save_timestamp(self):
        timestamp = os.path.getmtime(self.file_path)
        LOGGER.debug('timestamp: {}'.format(timestamp))
        return timestamp

    def _get_version(self):
        date_time = datetime.datetime.fromtimestamp(
            self._get_save_timestamp()).isoformat()
        LOGGER.debug('date_time: {}'.format(date_time))

        day, hour = date_time.split('T')
        nice_hour = hour.split('.')[0]
        nice_date = '_'.join([day, nice_hour])
        LOGGER.debug('nice_date: {}'.format(nice_date))
        return nice_date

    @staticmethod
    def reset_progress(status, max_value):
        LOGGER.info(status)
        progress = 0
        pm.progressWindow(
            edit=True, progress=progress, status=status,
            maxValue=max_value)
        return progress

    @staticmethod
    def end_progress():
        pm.progressWindow(endProgress=1)

    def start_step(self, func, max_progress):
        name_parts = func.__name__.split('_')
        if not name_parts[0]:
            del name_parts[0]
        action_name = name_parts[0]
        if action_name.endswith('e'):
            action_name = action_name[:-1]
        name_parts[0] = '{}ing'.format(action_name)
        nice_name_parts = [_.capitalize() for _ in name_parts]
        nice_name_parts.append('...')
        status = ' '.join(nice_name_parts)
        self.progress = self.reset_progress(status, max_progress)
