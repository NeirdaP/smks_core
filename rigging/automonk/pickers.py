from maya import cmds
import os
"""
# -----------------------------------------------------------------------------
# PICKER MEL COMMANDS ---------------------------------------------------------
All Anim command (includes Facial)

global string $pickrPrefix;
select -r ($pickrPrefix + "*_anim") ($pickrPrefix + "facial:*_anim");
string $sel[] = `ls -sl`;
headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");

# All Facial command

global string $pickrPrefix;
select -r ($pickrPrefix + "facial:*_anim");
string $sel[] = `ls -sl`;
headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");

# Additionnal command

global string $pickrPrefix;
select -r ($pickrPrefix + "*_anim");
select -d ($pickrPrefix + "all_anim_set"); string $sel[] = `ls -sl`;
headsUpMessage -time 2 ("Selected " + `size $sel` + " controllers");

# global string $pickrPrefix;
# -----------------------------------------------------------------------------
"""


def import_picker(tab):
    path = os.path.join(
        'L:', os.path.sep, 'RIGBANK', 'automonk', 'abx_picker',
        '{}_picker.ma'.format(tab))
    print('path: {}'.format(path))
    cmds.file(
        path, i=True, type="mayaAscii", ignoreVersion=True,
        mergeNamespacesOnClash=False, rpr='new')

def import_body_picker():
    import_picker('body')

def import_facial_picker():
    import_picker('facial')

def import_pickers():
    for tab in ('body', 'facial'):
        import_picker(tab)
