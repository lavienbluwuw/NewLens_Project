import numpy as np
from core.viz import pca_2d

def test_small_batch():
    assert pca_2d(np.ones((1,3))).shape==(1,2)
