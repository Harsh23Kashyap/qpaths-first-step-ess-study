"""Stand-in for the one helper the upstream qhelpers.py imports (machine_learning_helpers has no license).

Written from the call sites in qhelpers.learn_delta: BestMeter(mode="min", verbose=True), meter.step(value, **values)
and meter.best_obj[name]. No upstream helper code was read or copied.
"""


class BestMeter:
    def __init__(self, mode="min", verbose=False):
        if mode not in ("min", "max"):
            raise ValueError(mode)
        self.mode = mode
        self.verbose = verbose
        self.best = None
        self.best_obj = {}

    def step(self, value, **values):
        better = self.best is None or (value < self.best if self.mode == "min" else value > self.best)
        if better:
            self.best = value
            self.best_obj = dict(values)
        return better
