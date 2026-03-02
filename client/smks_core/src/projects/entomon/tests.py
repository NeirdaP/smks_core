# Maya
import maya.cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import similar_float_lists

# Core - Maya
from smks_core.src.maya.ui.viewports import get_viewport_visiblity
from smks_core.src.maya.core.nodes.attributes.constants import COLOR_CHANNELS
from smks_core.src.maya.core.nodes.naming.homonyms import get_scene_homonyms
from smks_core.src.pipe.kabaret.common import get_scene_info


class Test:
    def __init__(self, test_label):

        self.logger = LOGGER.getLogger(':')
        self.logger.setLevel(LOGGER.INFO)
        self.label = test_label
        self.carriage_return = '\n'
        self.dash = '[Test]'
        self.indent = ' ' * 4
        self.balise = '...'
        self.status = 'Done'
        self.issue = ''
        self.issue_points = ''

        self.report = ''

    def add_issue(self, issue, issue_points=[]):
        self.issue = issue
        self.issue_points = issue_points

    def compute_report(self):
        self.report = (
            ' '.join(
                (
                    self.carriage_return,
                    self.indent,
                    self.dash,
                    self.label,
                    self.balise,
                )
            )
        )

        self.logger.debug('checking issue...{}'.format(self.issue))
        if self.issue:
            self.status = 'Not Done'
            self.report = ' '.join(
                (
                    self.report,
                    self.status,
                    self.carriage_return,
                    self.indent * 2,
                    '>',
                    self.issue,
                    ':'
                )
            )
            for point in self.issue_points:
                issue_point = ' '.join(
                    (
                        self.carriage_return,
                        self.indent * 3,
                        '-',
                        point
                    )
                )
                self.report += issue_point
        else:
            self.report = ' '.join((self.report, self.status))

        self.logger.debug(self.report)
        return self.report


class NamespaceTest(Test):
    '''
    Check if some namespaces exists in the scene
    '''
    def __init__(self):
        super().__init__('No namespaces left')

    def run_test(self):
        maya.cmds.namespace(setNamespace=':')
        namespaces = maya.cmds.namespaceInfo(
            listOnlyNamespaces=True, recurse=True)
        for exception in ('UI', 'shared'):
            namespaces.remove(exception)
        if namespaces:
            self.logger.debug(namespaces)
            self.add_issue('Namespace(s) found', namespaces)

        return self.compute_report()


class DeltaMushTest(Test):
    '''
    Check if some delta mush node exists in the scene
    '''
    def __init__(self):
        super(DeltaMushTest, self).__init__('No delta mush left')

    def run_test(self):
        delta_mush_nodes = []

        unknown_type_nodes = maya.cmds.ls(type='unknown')
        for node_name in unknown_type_nodes:
            if 'deltaMush' in node_name:
                delta_mush_nodes.append(node_name)

        if delta_mush_nodes:
            self.add_issue('Deltamush node(s) found', delta_mush_nodes)

        return self.compute_report()


class ColoredShaderTest(Test):
    '''
    Check if some colored shaders exist in the scene and are applyied to
    character body mesh
    '''
    def __init__(self):
        super().__init__('Colored Shader Applyied')

    def run_test(self):
        shading_engines = maya.cmds.ls(type='shadingEngine')
        colored_shaders = []
        for shading_engine in shading_engines:
            shaders = maya.cmds.listConnections(
                    f'{shading_engine}.surfaceShader')
            if shaders:
                for shader in shaders:
                    for channel in COLOR_CHANNELS:
                        value = maya.cmds.getAttr(f'{shader}.c{channel}')
                        delta = 0.001
                        if (value > 0 + delta) and \
                                (value < 0.5 - delta or value > 0.5 + delta):
                            if shader not in colored_shaders:
                                colored_shaders.append(shader)

        if not colored_shaders:
            self.add_issue('No colored shader found')

        return self.compute_report()


class HideBonesTest(Test):
    '''
    Check if some colored shaders exist in the scene and are applyied to
    character body mesh
    '''
    def __init__(self):
        super().__init__('Bones are easily hideable')

    def run_test(self):
        bones = maya.cmds.ls(type='joint')
        visibility_connections = []
        unhideable_bones = []
        vis_attr = "MainOut_anim.joint_vis"
        if not maya.cmds.objExists(vis_attr):
            self.add_issue(
                'Attribute "MainOut_anim.joint_vis" does not exist')
            return self.compute_report()
        maya.cmds.setAttr(vis_attr, 0)
        for bone in bones:
            connections = maya.cmds.listConnections('.'.join((bone, 'v')))
            if connections:
                for connection in connections:
                    if connection not in visibility_connections:
                        visibility_connections.append(connection)
            else:
                if f'{bone}.drawStyle' != 2:
                    unhideable_bones.append(bone)

        always_visible_bones = get_viewport_visiblity(unhideable_bones)

        if always_visible_bones:
            self.add_issue(
                'Some Bones are not easily hideable', always_visible_bones)

        return self.compute_report()


SWITCH_MAX = 1


class StretchyAttrTest(Test):
    '''
    Check if every 'Stretchy' attribute in the scene is set to SWITCH_MAX
    '''
    def __init__(self):
        super().__init__(f'Stretchy attributes all set to {SWITCH_MAX}')

    def run_test(self):
        stretchy_attrs = maya.cmds.ls('*.stretchy', sn=True)
        wrongly_set_stretchy_attrs = []
        for attr in stretchy_attrs:
            if maya.cmds.getAttr(attr) != SWITCH_MAX:
                wrongly_set_stretchy_attrs.append(attr)

        if wrongly_set_stretchy_attrs:
            self.add_issue(f'Some Stretchy attributes are not set to '
                           f'{SWITCH_MAX}', wrongly_set_stretchy_attrs)

        return self.compute_report()


class VolumeAttrTest(Test):
    '''
    Check if every 'Volume' attribute in the scene is set to 1
    '''
    def __init__(self):
        super().__init__(f'Volume attributes all set to {SWITCH_MAX}')

    def run_test(self):
        volume_attrs = maya.cmds.ls('*.volume', sn=True)
        if volume_attrs:
            wrongly_set_volume_attrs = []
            for attr in volume_attrs:
                if maya.cmds.getAttr(attr) != SWITCH_MAX:
                    wrongly_set_volume_attrs.append(attr)

            if wrongly_set_volume_attrs:
                self.add_issue(f'Some Volume attributes are not set to '
                               f'{SWITCH_MAX}', wrongly_set_volume_attrs)

        return self.compute_report()


class NoHomonymsTest(Test):
    '''
    Check if any item shares his short name with an other item
    '''
    def __init__(self):
        super().__init__('No item has the same name as any other item in the '
                         'scene')

    def run_test(self):
        homonyms_dict = get_scene_homonyms()
        if homonyms_dict:
            homonyms = []
            for item, amount in homonyms_dict.items():
                homonyms.append(f'{item} ({amount})')

            if homonyms:
                self.add_issue('Some items share the same short name',
                               homonyms)

        return self.compute_report()


class ControlSetTest(Test):
    '''
    check if every member of control_set is named 'xxxxxx_anim'
    and if every item named 'xxxxxx_anim' is a member of the set
    '''
    def __init__(self):
        super().__init__("Every item in the control_set has '_anim' at the "
                         "end of its name")

    def run_test(self):
        control_sets = maya.cmds.ls('control_set', sn=True)
        wrongly_nammed_controller = []
        if not control_sets:
            self.add_issue('No control_set found', [])
        for control_set in control_sets:
            set_members = maya.cmds.sets('control_set', query=True)
            if not set_members:
                self.add_issue('No members found for {}'.format(control_set))

            for member in set_members:
                if member[-5:] != '_anim':
                    wrongly_nammed_controller.append(member)

            if wrongly_nammed_controller:
                self.add_issue('Some controllers are wrongly named',
                               wrongly_nammed_controller)

        return self.compute_report()


class AnimSuffixTest(Test):
    '''
    check if every member of control_set is named 'xxxxxx_anim'
    and if every item named 'xxxxxx_anim' is a member of the set
    '''
    def __init__(self):
        super().__init__("Every 'xxx_anim' item is a member of control_set.")

    def run_test(self):
        control_sets = maya.cmds.ls('control_set', sn=True)
        if not control_sets:
            self.add_issue('No control_set found', [])
        for control_set in control_sets:
            set_members = maya.cmds.sets('control_set', query=True)
            set_members = maya.cmds.ls(set_members, long=True)
            if not set_members:
                self.add_issue('No members found for {}'.format(control_set))

            anims = maya.cmds.ls('*_anim', long=True)

            not_member_anims = []
            for anim in anims:
                if anim not in set_members:
                    not_member_anims.append(anim)

            if not_member_anims:
                self.add_issue('Some controllers are not member of the '
                               'control set', not_member_anims)

        return self.compute_report()


class MainAnimTest(Test):
    '''
    Check if 'Main_anim' has a parent nammed 'MainOut_anim' that has a nurbs
    curve shape and a yellow color
    '''
    def __init__(self):
        super().__init__('Main controller has a second level controller to '
                         'help constraining the character')

    def run_test(self):
        main_controllers = maya.cmds.ls('Main_anim', sn=True)
        if not main_controllers:
            self.add_issue('No Main_anim controller could be found')
        main_controller = main_controllers[0]

        main_parents = maya.cmds.listRelatives('Main_anim')
        if not main_parents:
            self.add_issue(f'{main_controller} controller has no parent.')

        return self.compute_report()


class PoleVectorTest(Test):
    '''
    Check if 'pole vector' has a parent nammed 'MainOut_anim' that has a nurbs
    curve shape and a yellow color
    Arm pole vectors can follow Root, not only world or IK hand controller
    '''
    def __init__(self, limb, tip, parts=None):
        super().__init__(f'{limb} pole vectors can follow Root, not only world '
                         f'or IK {tip} controller')
        self.limb = limb
        self.tip = tip
        self.parts = ('')
        if parts:
            self.parts = parts

    def run_test(self):
        logger = self.logger
        # logger.setLevel(LOGGER.DEBUG)
        fly_name = 'Fly_anim'
        root_name = 'RootX_M_anim'
        for part in self.parts:
            for side in ('L', 'R'):
                pole_vector_name = f'Pole{part}{self.limb}_{side}_anim'
                ik_hand_name = f'IK{part}{self.limb}_{side}_anim'

                items = []
                default_translates = []
                default_rotates = []
                for item_name in (fly_name, root_name, pole_vector_name,
                                  ik_hand_name):
                    found_items = maya.cmds.ls(item_name, sn=True)
                    if not found_items:
                        self.add_issue(f'No item nammed "{item_name}" could '
                                       f'be found.')
                        return self.compute_report()
                    found_item = found_items[0]
                    items.append(found_item)
                fly, root, pole_vector, ik_hand = items

                default_translates = maya.cmds.xform(
                    pole_vector, q=True, ws=True, t=True)
                default_rotates = maya.cmds.xform(
                    pole_vector, q=True, ws=True, ro=True)

                if not pole_vector:
                    self.add_issue(f'No pole_vector controller could be '
                                   f'found for {pole_vector_name}')
                attr = "{}.parent".format(pole_vector)
                enum_name = maya.cmds.addAttr(attr, q=True, enumName=True)

                modes = enum_name.split(':')

                maya.cmds.setAttr('{}.follow'.format(ik_hand), 0)
                for i, mode in enumerate(modes):
                    follow = []
                    dont_follow = []
                    if mode == 'world':
                        dont_follow = [ik_hand, root]
                        follow = [fly]
                    elif mode == 'local':
                        dont_follow = [root]
                        follow = [ik_hand, fly]
                    elif mode == 'root':
                        dont_follow = [ik_hand]
                        follow = [root, fly]

                    maya.cmds.setAttr(attr, i)

                    for controller in dont_follow:
                        maya.cmds.setAttr(f'{controller}.tx', 10)
                        n_tr = maya.cmds.xform(pole_vector, q=True, ws=True,
                                               t=True)
                        n_ro = maya.cmds.xform(pole_vector, q=True, ws=True,
                                               ro=True)

                        similar_trans = similar_float_lists(n_tr,
                                                            default_translates)
                        similar_rot = similar_float_lists(n_ro,
                                                          default_rotates)

                        if similar_trans and similar_rot:
                            pass
                        else:
                            self.add_issue(f"'{pole_vector}' Pole vector "
                                           f"should not follow {controller} "
                                           f"in '{mode}' mode")
                        maya.cmds.setAttr(f'{controller}.tx', 0)

                    for controller in follow:
                        maya.cmds.setAttr(f'{controller}.tx', 10)
                        n_tr = maya.cmds.xform(pole_vector, q=True, ws=True,
                                               t=True)
                        n_ro = maya.cmds.xform(pole_vector, q=True, ws=True,
                                               ro=True)

                        similar_trans = similar_float_lists(n_tr,
                                                            default_translates)
                        similar_rot = similar_float_lists(n_ro,
                                                          default_rotates)
                        if similar_trans and similar_rot:
                            self.add_issue(f"'{pole_vector}' Pole vector "
                                           f"should follow {controller} in "
                                           f"'{mode}' mode")
                        maya.cmds.setAttr(f'{controller}.tx', 0)
        return self.compute_report()


class ArmPoleVectorTest(PoleVectorTest):
    '''
    Check if 'pole vector' has a parent nammed 'MainOut_anim' that has a nurbs
    curve shape and a yellow color
    Arm pole vectors can follow Root, not only world or IK hand controller
    '''
    def __init__(self):

        super(ArmPoleVectorTest, self).__init__('Arm', 'Hand', ('Up', 'Dn'))


class LegPoleVectorTest(PoleVectorTest):
    '''
    Check if 'pole vector' has a parent named 'MainOut_anim' that has a nurbs
    curve shape and a yellow color
    Arm pole vectors can follow Root, not only world or IK hand controller
    '''
    def __init__(self):
        super().__init__('Leg', 'Foot')


def run_tests():
    tests = (NamespaceTest, DeltaMushTest, ColoredShaderTest, HideBonesTest,
             StretchyAttrTest, VolumeAttrTest, NoHomonymsTest, ControlSetTest,
             AnimSuffixTest, MainAnimTest, ArmPoleVectorTest, LegPoleVectorTest
    )
    # print('\n\nEntomon Character Check...')

    current_character = get_scene_info('asset')
    if not current_character:
        current_character = "Unknown"

    print(f'Character: {current_character}')

    for test in tests:
        test_instance = test()
        print(test_instance.run_test())
