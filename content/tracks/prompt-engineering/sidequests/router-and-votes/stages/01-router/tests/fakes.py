"""Scripted models shared by every stage. No real model is ever called."""

import threading


class Scripted:
    """Answers with the given replies in order, records every call, and fails when it runs out."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = []
        self.lock = threading.Lock()

    def __call__(self, system, user):
        with self.lock:
            self.calls.append((system, user))
            if not self.replies:
                raise AssertionError(f"unexpected call number {len(self.calls)}")
            return self.replies.pop(0)


class ByUser:
    """Answers with the reply of the first key found in the user message; records every call."""

    def __init__(self, replies, default="NONE"):
        self.replies = replies
        self.default = default
        self.calls = []
        self.lock = threading.Lock()

    def __call__(self, system, user):
        with self.lock:
            self.calls.append((system, user))
        for key, reply in self.replies.items():
            if key in user:
                return reply
        return self.default
