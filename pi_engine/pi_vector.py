from dataclasses import dataclass
import numpy as np

@dataclass
class PIVector:
    r: float
    e: float
    a: float
    c: float
    f: float
    v: float
    h: float
    
    def magnitude(self):
        f_norm = min(1.0, self.f / 2.0)
        terms = [self.r**2, self.e**2, self.a**2, self.c**2, f_norm**2, self.v**2, self.h**2]
        return np.sqrt(sum(terms))
