def detect_trend(y_values):
    if all(earlier <= later for earlier, later in zip(y_values, y_values[1:])):
        return "整体趋势：上升"
    elif all(earlier >= later for earlier, later in zip(y_values, y_values[1:])):
        return "整体趋势：下降"
    else:
        return "整体趋势：波动"
