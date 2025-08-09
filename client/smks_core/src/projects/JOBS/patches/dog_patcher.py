from pymel import core as pm

from pymonk.src.api.assets import reset_all_assets_controllers_cmds
from pymonk.src.api.facades.pymonk_facade import PymonkFacade
from smks_core.src.linguistics.english.tools import print_list


from smks_core.src.projects.JOBS.kitsu_controller.jobs_kitsu_controller import JobsKitsuController
from smks_core.src.projects.JOBS.patches.abstract_patcher import (
    AbstractPatcher)

from smks_core.src.projects.JOBS.patches.config import (NAMESPACE,
                                                        COG_NULL,
                                                        DOG_RIG_COMPOUND_GRP)


class DogPatcher(AbstractPatcher):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.pymonk_controller = PymonkFacade()
        self.pymonk_asset = self.pymonk_controller.asset

        self.kitsu = JobsKitsuController()
        self.casting = self.kitsu.get_asset_casting(self.asset_name)
        self.namespace = NAMESPACE

        print(f'Printing with logger: {self.log}')
        self.log.info(f'self.asset_name: {self.asset_name}')
        self.log.info(f'self.tags: {self.tags}')
        self.log.info(f'self.log: {self.log}')
        self.log.info(f'self.pymonk_controller: {self.pymonk_controller}')
        self.log.info(f'self.pymonk_asset: {self.pymonk_asset}')
        self.log.info(f'self.kitsu: {self.kitsu}')
        self.log.info(f'self.namespace: {self.namespace}')
        print('--------')

        self._cog_null = pm.PyNode(COG_NULL)

        self._lineup_attr = self.maya_attr('position_anim.lineupSize')
        self.log.info(f'self.lineup_attr: {self.lineup_attr}')

        print_list(self.casting, 'casting')

    @property
    def rig_compound_grp(self):
        return DOG_RIG_COMPOUND_GRP

    def run(self):
        self.log.info(f'Patching character: {self.asset_name}...')
        if not self.asset_name.startswith('dog'):
            self.log.error(f'{self.asset_name} is not identified as a dog and '
                          f'should rather be patched using the HumanPatcher.')
            return

        self.remove_unnecessary_limbs()  # Optim

        actually_cast = self.patch_visibility()
        self.check_casting(actually_cast)  # Quality Check

        self.hide_and_show_rig_grps()  # Animation Settings
        self.set_general_settings()  # Animation Settings

        self.delete_guides_grp()  # Optim
        self.remove_skin_proxies()  # Optim

        self.set_lineup_size()  # Technical Settings

        self.set_casting_conditional_settings()  # Technical Settings

        self.set_asset_specific_settings()  # Technical Settings

        reset_all_assets_controllers_cmds()  # Animation Settings

        self.check_bake_output()

        super().run()
