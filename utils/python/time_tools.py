from datetime import datetime


def get_timestamp():
    """return current time as a timestamp yyyymmddhhmmss."""
    # datetime object containing current date and time
    now = datetime.now()
    print(("now =", now))
    # dd/mm/YY H:M:S
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    print(("date and time: ".format(timestamp)))
    return timestamp
