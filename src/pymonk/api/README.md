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
from smks_core.src.api import (set_asset_lod_from_namespace,
                               select_all_animation_controllers_from_namespace,
                               switch_limb_to_ik_from_selected,
                               switch_limb_to_fk_from_selected,
                               reset_selected_animation_controllers)

NAMESPACE = 'bernard_id1:'
set_asset_lod_from_namespace(NAMESPACE, 1)
select_all_animation_controllers_from_namespace(NAMESPACE)

switch_limb_to_ik_from_selected()

switch_limb_to_fk_from_selected()

reset_selected_animation_controllers()
```
