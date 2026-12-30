"""Numerical behavior of the global search objective (issue #336)."""

from unittest.mock import patch

import numpy as np
import pytest

from impedance.models.circuits import fitting


@pytest.fixture
def objective():
    # Inspect the same trial points independently of SciPy's search path.
    with patch.object(fitting, 'basinhopping', side_effect=StopIteration) as m:
        with pytest.raises(StopIteration):
            fitting.circuit_fit([1, 100], [5, 4], 'R0-p(CPE1,R1)',
                                [1, 1e-8, .8, 4], global_opt=True)
    return m.call_args.args[0]


@pytest.mark.filterwarnings('error::RuntimeWarning')
def test_invalid_cpe_trials(objective):
    valid = objective([1, 1e-8, .8, 4])
    assert 0 < valid < 1
    zero = objective([1, 0, .8, 4])
    assert zero > valid
    # Even a finite penalty can overflow a numerical derivative at Q = 0.
    assert np.isfinite(np.divide(valid - zero, 1e-8))
    for q, alpha in [(1e-8, 1000), (np.nan, .8), (np.inf, .8)]:
        assert objective([1, q, alpha, 4]) == zero
    assert objective([1e200, 1e-8, .8, 4]) == zero


@pytest.mark.parametrize('f, z', [
    ([np.nan], [1]), ([1], [complex(1, np.inf)]),
])
def test_nonfinite_input(f, z):
    with pytest.raises(ValueError, match='must be finite'):
        fitting.circuit_fit(f, z, 'R0', [1], global_opt=True)


def test_model_error_propagates(monkeypatch):
    def broken(*args):
        raise ValueError('invalid circuit')

    monkeypatch.setattr(fitting, 'wrapCircuit', lambda *args: broken)
    with pytest.raises(ValueError, match='invalid circuit'):
        fitting.circuit_fit([1], [1], 'R0', [1], global_opt=True, niter=0)
