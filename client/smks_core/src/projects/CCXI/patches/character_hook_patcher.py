from maya_tools.supa.lib.py_tools.hook_scripts.hook_rig_patcher import HookRigPatcher
from smks_core.src.logging.singletons import LOGGER


class CharacterHookPatcher(HookRigPatcher):
    def __init__(self, asset_name: str, logger=LOGGER):
        super().__init__(project_name='CCXI', logger=logger)
        self.logger.info(f'Patching asset: {asset_name}')

    def run(self):
        """Implement specific behavior here if necessary"""

        self.delete_guides_grp()  # Optim
        self.remove_skin_proxies()  # Optim
        super().run()
