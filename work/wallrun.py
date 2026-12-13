"""Rotate the complete ground cycle around the sole, without resampling."""
import numpy as np

MS = [32] * 12

def wallrun(src):
    for frame in src[26:38]:
        y,x = np.nonzero(frame)
        out = np.zeros_like(frame)
        # The wall is at column 83. Leave room below for the trailing cape.
        out[124-x, y-12] = frame[y,x]
        assert np.count_nonzero(out)==len(x)
        yield out
