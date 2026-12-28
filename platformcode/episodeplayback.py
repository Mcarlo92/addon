from platformcode.watchstatus import episode_watch_key


def should_advance_after_dialog(content_type, next_episode, continue_watching,
                                advance_requested, actual_time, total_time):
    if content_type != 'episode' or next_episode is None or not continue_watching:
        return False

    playback_completed = total_time > 0 and actual_time >= total_time - 1
    return advance_requested or playback_completed


def next_episode_from_queue(item, episode_queue):
    current_key = episode_watch_key(item)
    if current_key is None:
        return None

    for index, episode in enumerate(episode_queue):
        if episode_watch_key(episode) == current_key and index + 1 < len(episode_queue):
            next_episode = episode_queue[index + 1]
            return next_episode.clone() if hasattr(next_episode, 'clone') else next_episode

    return None
