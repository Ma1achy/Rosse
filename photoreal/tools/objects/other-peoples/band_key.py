import numpy as np
KEY = np.array([[6, 5, 22], [48, 14, 84], [122, 30, 98], [196, 56, 66], [236, 116, 34], [250, 190, 66], [255, 250, 214]], float)
def ramp(t, K=KEY): t = np.clip(t, 0, 1) * (len(K) - 1); i = np.minimum(t.astype(int), len(K) - 2); f = (t - i)[..., None]; return K[i] * (1 - f) + K[i + 1] * f
