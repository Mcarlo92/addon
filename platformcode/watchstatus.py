def has_reached_watched_threshold(actual_time, total_time, threshold):
    return total_time > 0 and actual_time >= total_time * threshold


def episode_watch_key(item):
    if getattr(item, 'contentType', None) != 'episode':
        return None

    labels = getattr(item, 'infoLabels', None) or {}
    season = labels.get('season', getattr(item, 'contentSeason', None))
    episode = labels.get('episode', getattr(item, 'contentEpisodeNumber', None))
    if season in (None, '') or episode in (None, ''):
        return None

    identity = None
    for label in ('tmdb_id', 'tvdb_id', 'imdb_id'):
        if labels.get(label):
            identity = '{}:{}'.format(label, labels[label])
            break
    if not identity:
        name = labels.get('tvshowtitle') or getattr(item, 'contentSerieName', None) or getattr(item, 'show', None)
        if not name:
            return None
        identity = 'name:{}'.format(' '.join(name.strip().lower().split()))

    try:
        season = str(int(season))
    except (TypeError, ValueError):
        season = str(season).strip().lower()
    try:
        episode = str(int(episode))
    except (TypeError, ValueError):
        episode = str(episode).strip().lower()

    return 'episode:{}:{}x{}'.format(identity, season, episode)


def set_episode_watched(item, watched_items, watched=True):
    key = episode_watch_key(item)
    if key is None:
        return False
    watched_items[key] = bool(watched)
    return True


def is_episode_watched(item, watched_items):
    key = episode_watch_key(item)
    return bool(key and watched_items.get(key, False))


def should_track_playback(item, media_url):
    return not media_url.startswith('plugin') or getattr(item, 'contentType', None) == 'episode'
