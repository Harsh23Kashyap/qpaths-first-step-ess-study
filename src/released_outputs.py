"""Load the authors' released Table 1 and Figure 4 pickles with an allowlist unpickler (no arbitrary callables)."""
import io
import os
import sys

import numpy as np
from pandas.compat import pickle_compat

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIS = os.path.join(PKG, "private", "code", "qpaths", "visualizations")
ALLOWED_ROOTS = ("pandas", "numpy", "src.particles.collectors")
ALLOWED_EXACT = {("builtins", "slice")}


class AllowlistUnpickler(pickle_compat.Unpickler):
    def find_class(self, module, name):
        allowed = any(module == root or module.startswith(root + ".") for root in ALLOWED_ROOTS)
        if (module, name) not in ALLOWED_EXACT and not allowed:
            raise RuntimeError(f"refusing to load {module}.{name}")
        return super().find_class(module, name)


def load(rel):
    np.float = float
    for path in (os.path.join(PKG, "src", "qpaths_shims"), os.path.join(PKG, "private", "code", "qpaths", "smc")):
        if path not in sys.path:
            sys.path.insert(0, path)
    with open(os.path.join(VIS, rel), "rb") as f:
        return AllowlistUnpickler(io.BytesIO(f.read())).load()
