class JitterCalculator:
    def __init__(self):
        self.prev_send = None
        self.prev_recv = None
        self.jitter = 0.0

    def update(self, send_ts: float, recv_ts: float) -> float:
        if self.prev_send is None or self.prev_recv is None:
            self.prev_send = send_ts
            self.prev_recv = recv_ts
            return self.jitter
        d = (recv_ts - self.prev_recv) - (send_ts - self.prev_send)
        diff = abs(d)
        self.jitter = self.jitter + (diff - self.jitter) / 16.0
        self.prev_send = send_ts
        self.prev_recv = recv_ts
        return self.jitter