from pathlib import Path

from maya import cmds

from smks_core.src.smks_utils.files import get_constant_from_file_ast
from smks_core.src.maya.core.nodes.attributes.utils import store_reset_data
from smks_core.src.pymel.core.nodes.attributes.utils import get_reset_data_dict
from maya_tools.src.lib.py_tools.projects.JOBS.abstract_patcher import (
    AbstractPatcher)


class PropPatcher(AbstractPatcher):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def set_asset_specific_settings(self):
        file_path = Path(self.hook_scripts_path,
                         'prop_settings.VALID.py')
        prop_settings = get_constant_from_file_ast(file_path,'PROP_SETTINGS')

        for attr, value in prop_settings.get(self.asset_name, []):
            self.log.info(f'Setting {attr} to {value}...')
            # cmds.setAttr(attr, value)
            node, attr_name = attr.split('.')
            reset_data = get_reset_data_dict(node)
            self.log.info(f'reset_data: {reset_data}')
            reset_data[attr_name] = value
            self.log.info(f'reset_data: {reset_data}')
            store_reset_data(f'{node}', reset_data)
            cmds.setAttr(attr, value)

    def run(self):
        if 'shopping' in self.tags:
            self.log.info(f'{self.asset_name} is tagged as a shopping prop '
                          f'and will not be patched.')
            return

        self.set_asset_specific_settings()

        super().run()
