class PipeTaskTypeError(Exception):
    def __init__(self, instance):
        super().__init__(f'Expected an Organ or Burrow task type, got: '
                         f'{type(instance)}.')
