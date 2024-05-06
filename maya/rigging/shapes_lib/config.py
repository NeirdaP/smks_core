class ShapePresets:
    ARROW = 'Arrow'
    ARROW2 = 'Arrow2'
    ARROW4 = 'Arrow4'
    BROW = 'Brow'
    CIRCLE = 'Circle'
    CUBE = 'Cube'
    EYES = 'Eyes'
    FINGERS = 'Fingers'
    FLY = 'Fly'
    FOCUS = 'Focus'
    HALFMOON = 'HalfMoon'
    HEART = 'Heart'
    LOCATORTHICK = 'LocatorThick'
    OCTAGON = 'Octagon'
    PAN = 'Pan'
    PIN = 'Pin'
    PIN4 = 'Pin4'
    POOP = 'Poop'
    ROUNDARROW = 'RoundArrow'
    SENZUBEAN = 'SenzuBean'
    SHIFTEDSQUARE = 'ShiftedSquare'
    SHIFTEDCIRCLE = 'ShiftedCircle'
    SHIFTEDCUBE = 'ShiftedCube'
    SPHERE = 'Sphere'
    SQUARE = 'Square'
    TILT = 'Tilt'
    AXES = 'Axes'
    KINEMATICS = 'Kinematics'


class Lib(object):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ROTATION_DICT = {(0, 0, 1): (90, 0, 0),
                              (1, 0, 0): (0, 0, -90),
                              (0, 0, -1): (-90, 0, 0),
                              (-1, 0, 0): (0, 0, 90),
                              (0, -1, 0): (180, 0, 0),
                              (0, 0, 0): (0, 0, 0)}


LIB_INSTANCE = Lib()
