class UserCancelledWarning(Warning):
    message = 'Cancelled by user.'

    def __init__(self, *args, **kwargs):
        super().__init__(self.message, *args, **kwargs)
