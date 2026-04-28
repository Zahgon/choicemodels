from __future__ import division

import numpy as np
from numpy.linalg import inv


def initialize_gpu():
    pass

# the keyword "inplace" for all of these functions re-uses the memory wherever
# possible use this if you don't want allocate more memory on the gpu which can
# be expensive, and don't need to reuse the matrix being transformed


def random(size, typ='numpy'):
    pass


class PMAT:

    def __init__(self, mat, typ='numpy'):
        self.typ = typ
        if (type(mat) != np.ndarray and
                type(mat) != np.matrix and
                type(mat) != np.float64):
            self.typ = 'cuda'
            self.mat = mat
        elif typ == 'numpy':
            self.mat = mat
        elif typ == 'cuda':
            self.mat = cm.CUDAMatrix(mat)

    def multiply(self, mat):
        pass

    def exp(self, inplace=False):
        pass

    def log(self, inplace=False):
        pass

    # find the first positive value along an axis - for use in doing random
    # choice
    def firstpositive(self, axis):
        pass

    def cumsum(self, axis):
        pass
        # elif self.typ == 'cuda':
        #  return PMAT(misc.cumsum(self.mat,axis=axis))

    def max(self, axis):
        pass
    
    def argmax(self, axis):
        pass

    def transpose(self):
        pass

    def reshape(self, rowlen, collen):
        pass

    def size(self):
        pass

    def sum(self, axis, shorten=0):
        pass

    def get_mat(self):
        pass

    def shape(self):
        pass

    def subtract(self, mat, inplace=False):
        pass

    def divide_by_row(self, rowvec, inplace=False):
        pass

    def multiply_by_row(self, rowvec, inplace=False):
        pass

    def multiply_by_col(self, colvec, inplace=False):
        pass

    def add_row_vec(self, rowvec, inplace=False):
        pass

    def add_col_vec(self, colvec, inplace=False):
        pass

    def element_multiply(self, mat, inplace=False):
        pass

    def element_add(self, mat, inplace=False):
        pass

    def clamptomin(self, val):
        pass

    def inftoval(self, val):
        pass

    def nantoval(self, val):
        pass

    def __str__(self):
        if self.typ == 'numpy':
            return str(self.mat)
        elif self.typ == 'cuda':
            return str(self.get_mat())
