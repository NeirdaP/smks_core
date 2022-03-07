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

# -----------------------------------------------------------------------------
# Select all
# -----------------------------------------------------------------------------
global string $pickrPrefix;
python("from smks_core.rigging import abx_picker");
python("abx_picker.select_all("+$pickrPrefix+")");
# -----------------------------------------------------------------------------

# -----------------------------------------------------------------------------
# select Body
# -----------------------------------------------------------------------------
global string $pickrPrefix;
python("from smks_core.rigging import abx_picker");
python("abx_picker.select_body(\""+$pickrPrefix+"\")");
# -----------------------------------------------------------------------------

# -----------------------------------------------------------------------------
# Select Facial
# -----------------------------------------------------------------------------
global string $pickrPrefix;
python("from smks_core.rigging import abx_picker");
python("abx_picker.select_facial(\""+$pickrPrefix+"\")");
# -----------------------------------------------------------------------------


# -----------------------------------------------------------------------------
# Switch Kinematics
# -----------------------------------------------------------------------------
global string $pickrPrefix;
python("from smks_core.rigging import abx_picker");
python("abx_picker.switch_r_arm_kinematics(\""+$pickrPrefix+"\")");
# -----------------------------------------------------------------------------


# -----------------------------------------------------------------------------
# Reset Attributes
# -----------------------------------------------------------------------------
global string $pickrPrefix;
python("from smks_core.rigging import abx_picker");
python("abx_picker.reset_attributes()");
# -----------------------------------------------------------------------------


"""


def import_picker(tab):
    path = os.path.join(
        'L:', os.path.sep, 'RIGBANK', 'automonk', 'abx_picker',
        '{}_picker.ma'.format(tab))
    print('path: {}'.format(path))
    imported_nodes = cmds.file(
        path,
        i=True,
        type="mayaAscii",
        ignoreVersion=True,
        mergeNamespacesOnClash=False,
        rpr='new',
        returnNewNodes=True
    )
    cmds.parent(imported_nodes, 'autoMonk_system_grp')
    return imported_nodes

def import_body_picker():
    return import_picker('body')

def import_facial_picker():
    return import_picker('facial')

def import_pickers():
    imported_nodes = []
    for tab in ('body', 'facial'):
        imported_nodes.extend(import_picker(tab))
    return imported_nodes
