from __future__ import print_function

import datetime
import logging
from collections import OrderedDict

import numpy as np
import pandas as pd
import pylogit
import scipy.optimize
import scipy.stats
from patsy import dmatrix
from statsmodels.iolib.table import SimpleTable

from .tools import MergedChoiceTable
from .tools import pmat
from .tools.pmat import PMAT


"""
#####################
NEW CLASS DEFINITIONS
#####################

"""


class MultinomialLogit(object):
    """
    A class with methods for estimating multinomial logit discrete choice models. Each
    observation is a choice scenario in which a chooser selects one alternative from a
    choice set of two or more. The fitted parameters represent a joint optimization of
    utility expressions that explains observed choices based on attributes of the
    alternatives and of the choosers.

    The input data needs to be in "long" format, with one row for each combination of
    chooser and alternative. Columns contain relevant attributes and identifiers. (If the
    choice sets are large, sampling of alternatives should be carried out before data is
    passed to this class.)

    The class constructor supports two use cases:

    1. The first use case is simpler and requires fewer inputs. Each choice scenario must
       have the same number of alternatives, and each alternative must have the same model
       expression (utility equation). This is typical when the alternatives are relatively
       numerous and homogenous, for example with travel destination choice or household
       location choice.

       The following parameters are required: 'data', 'observation_id_col', 'choice_col',
       'model_expression' in Patsy format. If data is provided as a MergedChoiceTable,
       the observation id and choice column names can be read directly from its metadata.

       To fit this type of model, ChoiceModels will use its own estimation engine adapted
       from the UrbanSim MNL codebase.

       Migration from 'urbansim.urbanchoice': Note that these requirements differ from
       the old UrbanSim codebase in a couple of ways. (1) The chosen alternatives need to
       be indicated in a column of the estimation data table instead of in a separate
       matrix, and (2) in lieu of indicating the number of alternatives in each choice
       set, the estimation data table should include an observation id column. These
       changes make the API more consistent with other use cases. See the
       MergedChoiceTable() class for tools and code examples to help with migration.

    2. The second use case is more flexible. Choice scenarios can have varying numbers of
       alternatives, and the model expression (utility equation) can be different for
       distinct alternatives. This is typical when there is a small number of alternatives
       whose salient characteristics vary, for example with travel mode choice.

       The following parameters are required: 'data', 'observation_id_col',
       'alternative_id_col', 'choice_col', 'model_expression' in PyLogit format,
       'model_labels' in PyLogit format (optional).

       To fit this type of model, ChoiceModels will use the PyLogit estimation engine.

    With either use case, the model expression can include attributes of both the choosers
    and the alternatives. Attributes of a particular alternative may vary for different
    choosers (distance, for example), but this must be set up manually in the input data.

    Note that prediction methods are in a separate class: see MultinomialLogitResults().

    Parameters
    ----------

    data : pd.DataFrame or choicemodels.tools.MergedChoiceTable
        A table of estimation data in "long" format, with one row for each combination of
        chooser and alternative. Column labeling must be consistent with the
        'model_expression'. May include extra columns.

    model_expression : Patsy 'formula-like' or PyLogit 'specification'
        For the simpler use case where each choice scenario has the same number of
        alternatives and each alternative has the same model expression, this should be a
        Patsy formula representing the right-hand side of the single model expression.
        This can be a string or a number of other data types. See here:
        https://patsy.readthedocs.io/en/v0.1.0/API-reference.html#patsy.dmatrix

        For the more flexible use case where choice scenarios have varying numbers of
        alternatives or the model expessions vary, this should be a PyLogit OrderedDict
        model specification. See here:
        https://github.com/timothyb0912/pylogit/blob/master/pylogit/pylogit.py#L116-L130

    observation_id_col : str, optional
        Name of column or index containing the observation id. This should uniquely 
        identify each distinct choice scenario. Not required if data is passed as a 
        MergedChoiceTable.

    choice_col : str, optional
        Name of column containing an indication of which alternative has been chosen in
        each scenario. Values should evaluate as binary: 1/0, True/False, etc. Not
        required if data is passed as a MergedChoiceTable.

    model_labels : PyLogit 'names', optional
        If the model expression is a PyLogit OrderedDict, you can provide a corresponding
        OrderedDict of labels. See here:
        https://github.com/timothyb0912/pylogit/blob/master/pylogit/pylogit.py#L151-L165

    alternative_id_col : str, optional
        Name of column or index containing the alternative id. This is only required if 
        the model expression varies for different alternatives. Not required if data is 
        passed as a MergedChoiceTable.

    initial_coefs : numeric or list-like of numerics, optional
        Initial coefficients (beta values) to begin the optimization process with. Provide
        a single value for all coefficients, or an array containing a value for each
        one being estimated. If None, initial coefficients will be 0.

    weights : 1D array, optional
        NOT YET IMPLEMENTED - Estimation weights.

    """
    def __init__(self, data, model_expression, observation_id_col=None, choice_col=None,
                 model_labels=None, alternative_id_col=None, initial_coefs=None,
                 weights=None):
        self._data = data
        self._model_expression = model_expression
        self._observation_id_col = observation_id_col
        self._alternative_id_col = alternative_id_col
        self._choice_col = choice_col
        self._model_labels = model_labels
        self._initial_coefs = initial_coefs
        self._weights = weights

        if isinstance(self._data, MergedChoiceTable):
            self._df = self._data.to_frame()
            self._observation_id_col = self._data.observation_id_col
            self._alternative_id_col = self._data.alternative_id_col
            self._choice_col = self._data.choice_col
        
        else:
            self._df = self._data
        
        if isinstance(self._model_expression, OrderedDict):
            self._estimation_engine = 'PyLogit'

            # parse initial_coefs
            if isinstance(self._initial_coefs, np.ndarray):
                pass
            elif isinstance(self._initial_coefs, list):
                self._initial_coefs = np.array(self._initial_coefs)
            elif (self._initial_coefs == None):
                self._initial_coefs = np.zeros(len(self._model_expression))
            else:
                self._initial_coefs = np.repeat(self._initial_coefs,
                                                len(self._model_expression))

        else:
            self._estimation_engine = 'ChoiceModels'
            self._numobs = self._df.reset_index()[[self._observation_id_col]].\
                                    drop_duplicates().shape[0]
            self._numalts = self._df.shape[0] // self._numobs

        return

    
    def fit(self):
        """
        Fit the model using maximum likelihood estimation. Uses either the ChoiceModels
        or PyLogit estimation engine as appropriate.

        Returns
        -------
        MultinomialLogitResults() object.

        """
        pass


    @property
    def estimation_engine(self):
        """
        'ChoiceModels' or 'PyLogit'.

        """
        pass


class MultinomialLogitResults(object):
    """
    The results class represents a fitted model. It can report the model fit, generate
    choice probabilties, etc.
    
    A full-featured results object is returned by MultinomialLogit.fit(). A results object
    with more limited functionality can also be built directly from fitted parameters and
    a model expression.

    Parameters
    ----------
    model_expression : str or OrderedDict
        Patsy 'formula-like' (str) or PyLogit 'specification' (OrderedDict).
    
    results : dict or object, optional
        Raw results as currently provided by the estimation engine. This should be
        replaced with a more consistent and comprehensive set of inputs.

    fitted_parameters : list of floats, optional
        If not provided, these will be extracted from the raw results.

    estimation_engine : str, optional
        'ChoiceModels' (default) or 'PyLogit'.

    """
    def __init__(self, model_expression, results=None, fitted_parameters=None, 
                 estimation_engine='ChoiceModels'):
        
        if (fitted_parameters is None) & (results is not None):
            if (estimation_engine == 'ChoiceModels'):
                fitted_parameters = results['fit_parameters']['Coefficient'].tolist()

        self.estimation_engine = estimation_engine
        self.model_expression = model_expression
        self.results = results
        self.fitted_parameters = fitted_parameters
        
    
    def __repr__(self):
    	return self.report_fit()

    
    def __str__(self):
        return self.report_fit()

    
    def get_raw_results(self):
        """
        Return the raw results as provided by the estimation engine. Dict or object.

        """
        pass

    
    def probabilities(self, data):
        """
        Generate predicted probabilities for a table of choice scenarios, using the fitted
        parameters stored in the results object.
        
        Parameters
        ----------
        data : choicemodels.tools.MergedChoiceTable
            Long-format table of choice scenarios. TO DO - accept other data formats.
        
        Expected class parameters
        -------------------------
        self.model_expression : patsy string
        self.fitted_parameters : list of floats
        
        Returns
        -------
        pandas.Series with indexes matching the input
        
        """
        pass
    
    
    def report_fit(self):
        """
        Print a report of the model estimation results.

        """
        pass


def summary_table(title=None, dep_var='', model_name='', method='', date='',
                  time='', aic=None, bic=None, num_obs=None, df_resid=None,
                  df_model=None, rho_squared=None, rho_bar_squared=None,
                  log_likelihood=None, null_log_likelihood=None, x_names=[], coefs=[],
                  std_errs=[], t_scores=[],p_values=[], alpha=None):
    """
    Generate a summary table of estimation results using Statsmodels SimpleTable. Still a
    work in progress.

    SimpleTable is maddening to work with, so it would be nice to find an alternative. It
    would need to support pretty-printing of formatted tables to plaintext and ideally
    also to HTML and Latex.

    At first it looked like we could use Statsmodels's summary table generator directly
    (iolib.summary.Summary), but this requires a Statsmodels results object as input and
    doesn't document which properties are pulled from it. PyLogit reverse engineered this
    for use in get_statsmodels_summary() -- so it's possible, but could be hard to
    maintain in the long run.

    We can't use PyLogit's summary table generator either. It requires a PyLogit
    model class as input, and we can't create one from results parameters. Oh well!

    """
    pass


"""
#############################
ORIGINAL FUNCTION DEFINITIONS
#############################

"""


logger = logging.getLogger(__name__)

# right now MNL can only estimate location choice models, where every equation
# is the same
# it might be better to use stats models for a non-location choice problem

# data should be column matrix of dimensions NUMVARS x (NUMALTS*NUMOBVS)
# beta is a row vector of dimensions 1 X NUMVARS


def mnl_probs(data, beta, numalts):
    pass


def get_hessian(derivative):
    pass


def get_standard_error(hessian):
    pass

# data should be column matrix of dimensions NUMVARS x (NUMALTS*NUMOBVS)
# beta is a row vector of dimensions 1 X NUMVARS


def mnl_loglik(beta, data, chosen, numalts, weights=None, lcgrad=False,
               stderr=0):
    pass


def mnl_estimate(data, chosen, numalts, GPU=False, coeffrange=(-1000, 1000),
                 weights=None, lcgrad=False, beta=None):
    """
    Calculate coefficients of the MNL model.

    Parameters
    ----------
    data : 2D array
        The data are expected to be in "long" form where each row is for
        one alternative. Alternatives are in groups of `numalts` rows per
        choosers. Alternatives must be in the same order for each chooser.
    chosen : 2D array
        This boolean array has a row for each chooser and a column for each
        alternative. The column ordering for alternatives is expected to be
        the same as their row ordering in the `data` array.
        A one (True) indicates which alternative each chooser has chosen.
    numalts : int
        The number of alternatives.
    GPU : bool, optional
    coeffrange : tuple of floats, optional
        Limits of (min, max) to which coefficients are clipped.
    weights : ndarray, optional
    lcgrad : bool, optional
    beta : 1D array, optional
        Any initial guess for the coefficients.

    Returns
    -------
    log_likelihood : dict
        Dictionary of log-likelihood values describing the quality of
        the model fit. The  following keys is entered into `log_likelihood`.
        
        aic : float
            Akaike information criterion for an estimated model. 
            aic =  -2 * log_likelihood + 2 * num_estimated_parameters 
        
        bic : float
            Bayesian information criterion for an estimated model. 
            bic = -2 * log_likelihood + log(num_observations) * num_parameters
        
        num_obs : int
            Number of observations in the model.

        df_model : int
            The number of parameters estimated in this model.

        df_resid : int
            The number of observations minus the number of estimated parameters.

        llnull : float
            Value of the constant-only loglikelihood
        
        ll : float
            Value of the loglikelihood

        rho_squared  : float
            McFadden's pseudo-R-squared. 
            rho_squared = 1.0 - final_log_likelihood / null_log_likelihood

        rho_bar_squared : float
            rho_bar_squared = 1.0 - ((final_log_likelihood - num_est_parameters) /
                             null_log_likelihood)


    fit_parameters : pandas.DataFrame
        Table of fit parameters with columns 'Coefficient', 'Std. Error',
        'T-Score', and 'P-Values. Each row corresponds to a column in `data` and are given
        in the same order as in `data`.

    See Also
    --------
    scipy.optimize.fmin_l_bfgs_b : The optimization routine used.

    """
    pass
