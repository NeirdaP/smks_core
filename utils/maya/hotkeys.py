from smks_core.utils.maya import animation
import pymel.core as pm

#     _          _                 _   _
#    / \   _ __ (_)_ __ ___   __ _| |_(_) ___  _ __
#   / _ \ | '_ \| | '_ ` _ \ / _` | __| |/ _ \| '_ \
#  / ___ \| | | | | | | | | | (_| | |_| | (_) | | | |
# /_/   \_\_| |_|_|_| |_| |_|\__,_|\__|_|\___/|_| |_|
toggleMoveTool = pm.nameCommand(
    'toggleMoveTool',
    command='python("animation.toggleManipTool(\'Move\')")',
    annotation='toggleMoveTool Command')
pm.hotkey(keyShortcut='w', alt=True, name=toggleMoveTool)

toggleRotateTool = pm.nameCommand(
    'toggleRotateTool',
    command='python("animation.toggleManipTool(\'Rotate\')")',
    annotation='toggleRotateTool Command')
pm.hotkey(keyShortcut='e', alt=True, name=toggleRotateTool)
