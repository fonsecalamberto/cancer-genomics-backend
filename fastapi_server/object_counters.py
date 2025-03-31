from enum import Enum
from threading import Lock


class ThreadSafeCounter():
    def __init__(self):
        self._counter = 0
        self._lock = Lock()

    def increment(self):
        with self._lock:
            self._counter += 1
        return self._counter
    
    def value(self):
        with self._lock:
            return self._counter

    def set(self, value):
        with self._lock:
            self._counter = value

class CountableObject(str, Enum):
    batch = 'batch'
    patient = 'patient'

counters = {obj: ThreadSafeCounter() for obj in [e.value for e in CountableObject]}

async def issue_object_code(obj: CountableObject):
    global counters
    result = counters[obj].increment()
    return f'{result:05X}'