def should_advance_after_dialog(content_type, next_episode, continue_watching,
                                advance_requested, actual_time, total_time):
    if content_type != 'episode' or next_episode is None or not continue_watching:
        return False

    playback_completed = total_time > 0 and actual_time >= total_time - 1
    return advance_requested or playback_completed
