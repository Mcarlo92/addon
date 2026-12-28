def has_reached_watched_threshold(actual_time, total_time, threshold):
    return total_time > 0 and actual_time >= total_time * threshold
