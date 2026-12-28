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

    current_series = current_key.rsplit(':', 1)[0]
    series_queue = []
    for episode in episode_queue:
        episode_key = episode_watch_key(episode)
        if episode_key and episode_key.rsplit(':', 1)[0] == current_series:
            series_queue.append((episode, episode_key))

    for index, episode in enumerate(series_queue):
        if episode[1] == current_key and index + 1 < len(series_queue):
            next_episode = series_queue[index + 1][0]
            return next_episode.clone() if hasattr(next_episode, 'clone') else next_episode

    return None
