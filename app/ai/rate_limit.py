"""Basic per-user, per-process sliding-window rate limit."""
from collections import deque
from threading import Lock
from time import monotonic

_requests = {}
_lock = Lock()

def allow_request(user, limit=10, window=60):
    now = monotonic()
    with _lock:
        for key in list(_requests):
            if now - _requests[key][-1] >= window:
                del _requests[key]
        history = _requests.setdefault(user, deque())
        while history and now - history[0] >= window:
            history.popleft()
        if len(history) >= limit:
            return False
        history.append(now)
        return True
