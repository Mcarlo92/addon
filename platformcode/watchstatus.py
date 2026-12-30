def has_reached_watched_threshold(actual_time, total_time, threshold):
    return total_time > 0 and actual_time >= total_time * threshold


def _episode_watch_keys(item):
    if getattr(item, 'contentType', None) != 'episode':
        return []

    labels = getattr(item, 'infoLabels', None) or {}
    season = labels.get('season', getattr(item, 'contentSeason', None))
    episode = labels.get('episode', getattr(item, 'contentEpisodeNumber', None))
    if season in (None, '') or episode in (None, ''):
        return []

    identities = []
    name = labels.get('tvshowtitle') or getattr(item, 'contentSerieName', None) or getattr(item, 'show', None)
    if name:
        normalized_name = ' '.join(str(name).strip().lower().split())
        if normalized_name:
            identities.append('name:{}'.format(normalized_name))

    for label in ('tmdb_id', 'tvdb_id', 'imdb_id'):
        if labels.get(label):
            identities.append('{}:{}'.format(label, labels[label]))
    if not identities:
        return []

    try:
        season = str(int(season))
    except (TypeError, ValueError):
        season = str(season).strip().lower()
    try:
        episode = str(int(episode))
    except (TypeError, ValueError):
        episode = str(episode).strip().lower()

    return ['episode:{}:{}x{}'.format(identity, season, episode) for identity in identities]


def episode_watch_key(item):
    keys = _episode_watch_keys(item)
    return keys[0] if keys else None


def set_episode_watched(item, watched_items, watched=True):
    keys = _episode_watch_keys(item)
    if not keys:
        return False
    for key in keys:
        watched_items[key] = bool(watched)
    return True


def is_episode_watched(item, watched_items):
    for key in _episode_watch_keys(item):
        state = watched_items.get(key)
        if state is not None:
            return bool(state)
    return False


def should_track_playback(item, media_url):
    return not media_url.startswith('plugin') or getattr(item, 'contentType', None) == 'episode'
