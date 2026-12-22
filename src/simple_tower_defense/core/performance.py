"""Bounded frame telemetry, independent of Pygame."""

from collections import deque
from math import ceil, isfinite


def summarize(samples):
    """Return mean and nearest-rank 95th percentile in the input units."""
    if not samples:
        return 0.0, 0.0
    ordered = sorted(samples)
    return sum(ordered) / len(ordered), ordered[ceil(len(ordered) * 0.95) - 1]


class FrameMetrics:
    def __init__(self, capacity=120):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("Capacity must be a positive integer.")
        self.update_samples = deque(maxlen=capacity)
        self.render_samples = deque(maxlen=capacity)

    def record(self, update_ms, render_ms):
        if any(not isfinite(value) or value < 0 for value in (update_ms, render_ms)):
            raise ValueError("Frame durations must be finite and nonnegative.")
        self.update_samples.append(update_ms)
        self.render_samples.append(render_ms)

    def clear(self):
        self.update_samples.clear()
        self.render_samples.clear()

    def summary(self):
        return summarize(self.update_samples), summarize(self.render_samples)
