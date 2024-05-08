# Pymonk Animation API

Pymonk comes with a collection of tools to help animating the assets that were 
rigged with it.

## Features
There are basically 3 types of entities you can use during animation:
- asset: this allows to ask the entire asset to realise operations on each 
  and every part that is has. Useful to select, reset or mirror all the 
  animation controllers or to set the level of detail for the entire asset 
  at once.
- limb: this allows to ask a specific limb to realise operations. Useful 
  to reset en entire arm or leg, or switch it to a different kinematics 
  mode such as forward or inverse kinematics (fk / ik). 
- animation_controller: this allows to ask a specific controller, or group 
  of controllers to realise operations such as resetting

## Usecase

```python
from smks_core.pymonk.api.picker import (set_asset_lod_from_namespace,
                                         reset_selected)
from smks_core.pymonk.api._private import _switch_limb_to_ik,
  _switch_limb_to_fk

NAMESPACE = 'bernard_id1:'
ANIMATION_CONTROLLER = f'{NAMESPACE}l_littlefinger_2_anim'

set_asset_lod_from_namespace(NAMESPACE, 2)

_switch_limb_to_ik(ANIMATION_CONTROLLER)  # snap ik from fk and set to ik Mode

_switch_limb_to_fk(ANIMATION_CONTROLLER)  # snap fk from ik and set to fk Mode

reset_selected()  # reset all selected transforms' attributes including custom
```
