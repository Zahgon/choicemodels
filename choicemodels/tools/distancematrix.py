"""
Utilities for constructing pairwise distance matrices and calculating which
geographies are within various distance bands of some reference geography
"""




import numpy as np
import pandas as pd
from itertools import tee
from scipy.spatial.distance import squareform, pdist




def great_circle_vec(lat1, lng1, lat2, lng2, earth_radius=6371009):
    """
    Vectorized function to calculate the great-circle distance between two
    points or between vectors of points. This function is borrowed from OSMnx:
    https://github.com/gboeing/osmnx

    Parameters
    ----------
    lat1 : float or vector of floats
    lng1 : float or vector of floats
    lat2 : float or vector of floats
    lng2 : float or vector of floats
    earth_radius : numeric
        radius of earth in units in which distance will be returned (default is
        meters)

    Returns
    -------
    distance : float or vector of floats
        distance or vector of distances from (lat1, lng1) to (lat2, lng2) in
        units of earth_radius
    """
    pass




def great_circle_distance_matrix(df, x, y, earth_radius=6371009,
                                 return_int=True):
    """
    Calculate a pairwise great-circle distance matrix from a DataFrame of
    points. Distances returned are in units of earth_radius (default is meters).

    Parameters
    ----------
    df : pandas DataFrame
        a DataFrame of points, uniquely indexed by place identifier (e.g., tract
        ID or parcel ID), represented by x and y coordinate columns
    x : str
        label of the x coordinate column in the DataFrame
    y : str
        label of the y coordinate column in the DataFrame
    earth_radius : numeric
        radius of earth in units in which distance will be returned (default is
        meters)
    return_int : bool
        if True, convert all distances to integers

    Returns
    -------
    pandas Series
        Multi-indexed distance vector in units of df's values, with top-level
        index representing "from" and second-level index representing "to".
    """
    pass




def euclidean_distance_matrix(df):
    """
    Calculate a pairwise euclidean distance matrix from a DataFrame of points.
    Distances returned are in units of x and y columns.

    Parameters
    ----------
    df : pandas DataFrame
        a DataFrame of points, uniquely indexed by place identifier (e.g., tract
        ID or parcel ID), represented by x and y coordinate columns

    Returns
    -------
    pandas Series
        Multi-indexed distance vector in units of df's values, with top-level
        index representing "from" and second-level index representing "to".
    """
    pass




def network_distance_matrix(df, x, y):
    """
    Calculate a pairwise network distance matrix from a DataFrame of points.

    Parameters
    ----------
    df : pandas DataFrame
        a DataFrame of points, uniquely indexed by place identifier (e.g., tract
        ID or parcel ID), represented by x and y coordinate columns
    x : str
        label of the x coordinate column in the DataFrame
    y : str
        label of the y coordinate column in the DataFrame

    Returns
    -------
    None
    """

    # placeholder until implementation of network distance matrix calculation
    raise NotImplementedError('network_distance_matrix is not currently implemented')




def distance_matrix(df, method='euclidean', x='lng', y='lat',
                    earth_radius=6371009, return_int=True):
    """
    Calculate a pairwise distance matrix from a DataFrame of two-dimensional
    points.

    Parameters
    ----------
    df : pandas DataFrame
        a DataFrame of points, uniquely indexed by place identifier (e.g., tract
        ID or parcel ID), represented by x and y coordinate columns
    method : str
        {'euclidean', 'greatcircle', 'network'}
        which algorithm to use for calculating pairwise distances
    x : str
        if method='greatcircle' or 'network', label of the x coordinate column
        in the DataFrame
    y : str
        if method='greatcircle' or 'network', label of the y coordinate column
        in the DataFrame
    earth_radius : numeric
        if method='greatcircle', radius of earth in units in which distance will
        be returned (default is meters)
    return_int : bool
        if method='greatcircle', if True, convert all distances to integers

    Returns
    -------
    pandas Series
        Multi-indexed distance vector in units of df's values, with top-level
        index representing "from" and second-level index representing "to".
    """
    pass




def pairwise(iterable):
    """
    Iterate through a list, pairwise.

    Parameters
    ----------
    iterable : list-like
        the list-like object to iterate through pairwise

    Returns
    -------
    zip
        a zipped iterable of pairwise tuples
    """
    pass




def distance_bands(dist_vector, distances):
    """
    Identify all geographies located within each distance band of each
    geography.

    The list of distances is treated pairwise to create distance bands, with
    the first element of each pair forming the band's inclusive lower limit and
    the second element of each pair forming the band's exclusive upper limit.
    For example, if distances=[0, 10, 30], band 0 will contain all geographies
    with a distance >= 0 and < 10 units (e.g., meters) from the reference
    geography, and band 1 will contain all geographies with a distance >= 10
    and < 30 units from the reference geography.

    To make the final distance band include all geographies beyond a certain
    distance, make the final value in the distances list np.inf.

    Parameters
    ----------
    dist_vector : pandas Series
        Multi-indexed distance vector in units of df's values, with top-level
        index representing "from" and second-level index representing "to".
    distances : list
        a list of distance band increments

    Returns
    -------
    pandas Series
        a series multi-indexed by geography ID and distance band number, with
        values of arrays of geography IDs with the corresponding distances from
        that ID
    """
    pass
