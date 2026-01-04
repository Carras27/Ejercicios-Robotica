# Feel free to add variables and helper functions to this file.
# Do NOT rename or remove the given functions!

N = 80
history = []
def moving_average(pos):
    """
    Do NOT rename or remove this function!
    Implement a moving average filter.
    :param pos: The latest value that is passed to the filter
    :return: The filtered value
    """
    history.append(pos)

    if len(history) > N:
        history.pop(0)

    filtered = sum(history) / len(history)
    return filtered

