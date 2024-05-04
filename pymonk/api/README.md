# Pymonk Animation API

Pymonk comes with a collection of tools to help animation the assets rigged 
with it.

## Features


## Usecase

from smks_core.pymonk.api.picker import (set_asset_lod_from_namespace, 
                                         switch_limb_to_ik, switch_limb_to_fk, 
                                         reset_selected)

NAMESPACE = 'bernard_id1:'
ANIMATION_CONTROLLER = f'{NAMESPACE}l_littlefinger_2_anim'

switch_limb_to_ik(ANIMATION_CONTROLLER)  # snap ik from fk and set to ik Mode

switch_limb_to_fk(ANIMATION_CONTROLLER)  # snap fk from ik and set to fk Mode

reset_selected()  # reset all selected transforms' attributes including custom
