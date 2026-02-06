"""
NumPy compatibility shim for imagehash library.
Adds missing numpy.mean function that was removed in NumPy 2.0
"""

import numpy

# Add numpy.mean if it doesn't exist (NumPy >= 2.0)
if not hasattr(numpy, 'mean'):
    def mean(a, axis=None, dtype=None, out=None, keepdims=False, *, where=True):
        """
        Compute the arithmetic mean along the specified axis.
        
        This is a compatibility shim for NumPy >= 2.0 where numpy.mean was
        removed in favor of array.mean() method.
        """
        if hasattr(a, 'mean'):
            return a.mean(axis=axis, dtype=dtype, out=out, keepdims=keepdims)
        else:
            arr = numpy.asarray(a)
            return arr.mean(axis=axis, dtype=dtype, out=out, keepdims=keepdims)
    
    numpy.mean = mean

