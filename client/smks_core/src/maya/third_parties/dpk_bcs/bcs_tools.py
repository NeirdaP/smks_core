from maya import cmds
from smks_core.src.logging.singletons import LOGGER

"""
Flavien — 10/02/2023 12:36
Hello Hello !

Je suis en train de Dev avec l'api BCS et je suis confronte a un pb de weightPos
Je cherche a creer 2 weightPosition sous un seul weight j'utilise la commande :
DPK_bcs -e -createWeight -n "jawOpen" -bi true "DPK_bcs1";

DPK_bcs -e -createWPos -w 0 "DPK_bcs1";
DPK_bcs -e -wPosPosition -1 -wPosInterp linear -wPos 1 "DPK_bcs1";

tout marche bien mais quand je veux creer le deuxieme :
DPK_bcs -e -createWPos -w 0 "DPK_bcs1";
DPK_bcs -e -wPosPosition 1 -wPosInterp linear -wPos 2 "DPK_bcs1";


je me retrouve avec un nouveau Weight pos mais sous un group cette fois ci... et impossible de construire sans ce group,
Est ce que quelqu'un a deja eu a faire a ce pb ? 
API : https://www.stargrav.com/bcs/docs/data/lv2-cmd-bcs.html#cmd-bcs

----
Notnal — 11/02/2023 00:50
Il faut que tu spécifie un weight pis group
Chez moi je fais ça comme ça :
index = mel.eval('DPK_bcs -e -wPosGrp %s -createWPos -wPosPosition %s "%s"' % (get_wp_index[0], in_between_value, data['bs_node']))
"""

def get_bcs_nodes():
    bcs_nodes = cmds.ls(type='DPK_bcs')
    LOGGER.info('{} DPK_bcs nodes were found un the scene'.format(
        len(bcs_nodes)))
    return bcs_nodes


def clean_bcs_nodes(bcs_nodes=[]):
    """
    Remove every bcs_node from the current scene
    """
    if not bcs_nodes:
        bcs_nodes = get_bcs_nodes()
    cmds.delete(bcs_nodes)
