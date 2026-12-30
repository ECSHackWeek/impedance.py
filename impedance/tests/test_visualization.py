import matplotlib.pyplot as plt
import numpy as np
from impedance.visualization import plot_altair, plot_bode, plot_nyquist
from impedance.visualization import plot_residuals
import json


def test_plot_bode():

    f = [1, 10, 100]
    Z = np.array([1, 2, 3]) + 1j*np.array([2, 3, 4])

    # pass axes
    _, axes = plt.subplots(nrows=2)
    axes = plot_bode(f, Z, scale=10, axes=axes)

    xs, ys = axes[0].lines[0].get_xydata().T
    assert (xs == f).all() and (ys == np.abs(Z)).all()

    xs, ys = axes[1].lines[0].get_xydata().T
    assert (xs == f).all() and (ys == -np.angle(Z, deg=True)).all()

    # don't pass axes
    axes = plot_bode(f, Z, scale=10)

    xs, ys = axes[0].lines[0].get_xydata().T
    assert (xs == f).all() and (ys == np.abs(Z)).all()

    xs, ys = axes[1].lines[0].get_xydata().T
    assert (xs == f).all() and (ys == -np.angle(Z, deg=True)).all()


def test_plot_nyquist():

    Z = np.array([1, 2, 3]) + 1j*np.array([2, 3, 4])

    # pass axes
    _, ax = plt.subplots()
    ax = plot_nyquist(Z, scale=10, ax=ax)
    xs, ys = ax.lines[0].get_xydata().T
    assert (xs == Z.real).all() and (ys == -Z.imag).all()

    # don't pass axes
    ax = plot_nyquist(Z, scale=10)
    xs, ys = ax.lines[0].get_xydata().T
    assert (xs == Z.real).all() and (ys == -Z.imag).all()


def test_plot_altair():
    frequencies = [1000.0, 1.0, 0.01]
    Z = np.array([1, 2, 3]) + 1j*np.array([2, 3, 4])

    chart = plot_altair({'data': {'f': frequencies, 'Z': Z},
                         'fit': {'f': frequencies, 'Z': Z, 'fmt': '-'}},
                        size=400)

    datasets = json.loads(chart.to_json())['datasets']
    for dataset in datasets.keys():
        assert len(datasets[dataset]) == len(Z)


def test_plot_residuals():

    f = [1, 10, 100]
    res_real = np.array([1, 2, 3])
    res_imag = np.array([2, 3, 4])

    _, ax = plt.subplots()
    ax = plot_residuals(ax, f, res_real, res_imag)

    xs, ys = ax.lines[0].get_xydata().T
    # Multiply x100 because plots are %
    assert (xs == f).all() and (ys == res_real * 100).all()

    xs, ys = ax.lines[1].get_xydata().T
    assert (xs == f).all() and (ys == res_imag * 100).all()


def test_plot_style_kwargs_no_redundant_warnings():
    import warnings
    import pytest

    f = [1, 10, 100]
    Z = np.array([1, 2, 3]) + 1j * np.array([2, 3, 4])
    res_real = np.array([1, 2, 3])
    res_imag = np.array([2, 3, 4])

    plt.close('all')
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')

        fig, ax = plt.subplots()
        plot_nyquist(Z, ls='', marker='s', ax=ax)
        assert ax.lines[0].get_linestyle() == 'None'
        assert ax.lines[0].get_marker() == 's'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='ro-', linestyle='--', ax=ax)
        assert ax.lines[0].get_linestyle() == '--'
        assert ax.lines[0].get_marker() == 'o'
        assert ax.lines[0].get_color() == 'r'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='o', color='g', ax=ax)
        assert ax.lines[0].get_linestyle() == 'None'
        assert ax.lines[0].get_marker() == 'o'
        assert ax.lines[0].get_color() == 'g'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='C0.-', c='k', ax=ax)
        assert ax.lines[0].get_linestyle() == '-'
        assert ax.lines[0].get_marker() == '.'
        assert ax.lines[0].get_color() == 'k'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='none', color='b', ax=ax)
        assert ax.lines[0].get_linestyle() == '-'
        assert ax.lines[0].get_marker() == 'None'
        assert ax.lines[0].get_color() == 'b'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='none', marker='o', ax=ax)
        assert ax.lines[0].get_linestyle() == '-'
        assert ax.lines[0].get_marker() == 'o'
        assert ax.lines[0].get_color() == 'none'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='#ff0000', color='g', ax=ax)
        assert ax.lines[0].get_linestyle() == '-'
        assert ax.lines[0].get_color() == 'g'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='tab:blue', c='m', ax=ax)
        assert ax.lines[0].get_linestyle() == '-'
        assert ax.lines[0].get_color() == 'm'
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_nyquist(Z, fmt='1', color='g', ax=ax)
        assert ax.lines[0].get_linestyle() == 'None'
        assert ax.lines[0].get_marker() == '1'
        assert ax.lines[0].get_color() == 'g'
        plt.close(fig)

        fig, axes = plt.subplots(nrows=2)
        plot_bode(f, Z, ls='-', marker='', axes=axes)
        assert axes[0].lines[0].get_linestyle() == '-'
        assert axes[0].lines[0].get_marker() == ''
        assert axes[1].lines[0].get_linestyle() == '-'
        assert axes[1].lines[0].get_marker() == ''
        plt.close(fig)

        fig, ax = plt.subplots()
        plot_residuals(ax, f, res_real, res_imag, linestyle=':', marker='x')
        assert ax.lines[0].get_linestyle() == ':'
        assert ax.lines[0].get_marker() == 'x'
        plt.close(fig)

    assert caught == [], [str(w.message) for w in caught]

    _, ax = plt.subplots()
    with pytest.raises(ValueError):
        plot_nyquist(Z, fmt='invalid_fmt', ls='--')
    plt.close('all')


def test_parse_fmt_edge_cases():
    from impedance.visualization import _parse_fmt

    assert _parse_fmt('') == (None, None, None)
    assert _parse_fmt('none') == (None, None, 'none')
    assert _parse_fmt('NONE') == (None, None, 'NONE')
    assert _parse_fmt('#ff0000') == (None, None, '#ff0000')
    assert _parse_fmt('tab:blue') == (None, None, 'tab:blue')
    assert _parse_fmt('0.5') == (None, None, '0.5')
    assert _parse_fmt('1') == ('None', '1', None)
    assert _parse_fmt('0') is None
    assert _parse_fmt('--') == ('--', None, None)
    assert _parse_fmt('-.') == ('-.', None, None)
    assert _parse_fmt(':') == (':', None, None)
    assert _parse_fmt(' ') == (' ', None, None)
    assert _parse_fmt('C10o--') == ('--', 'o', 'C10')
    assert _parse_fmt('o') == ('None', 'o', None)
    assert _parse_fmt(123) is None
    assert _parse_fmt('C0C1') is None
    assert _parse_fmt('rC0') is None
    assert _parse_fmt('rr') is None
    assert _parse_fmt('---') is None
    assert _parse_fmt('----') is None
    assert _parse_fmt('::') is None
    assert _parse_fmt('oo') is None
    assert _parse_fmt('?') is None


def test_plot_altair_no_deprecation_warnings(monkeypatch):
    import warnings
    import altair as alt

    frequencies = [1000.0, 1.0, 0.01]
    Z = np.array([1, 2, 3]) + 1j * np.array([2, 3, 4])

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        chart = plot_altair({'data': {'f': frequencies, 'Z': Z},
                             'fit': {'f': frequencies, 'Z': Z, 'fmt': '-'}},
                            size=400)
        spec = json.loads(chart.to_json())

        # Single-format inputs (line-only and marker-only)
        line_only = plot_altair(
            {'fit': {'f': frequencies, 'Z': Z, 'fmt': '-'}}, size=400
        )
        json.loads(line_only.to_json())
        marker_only = plot_altair(
            {'data': {'f': frequencies, 'Z': Z}}, size=400
        )
        json.loads(marker_only.to_json())

    assert caught == [], [str(w.message) for w in caught]
    assert len(spec['datasets']) == 2

    # Exercise Altair < 5 compatibility fallback path
    orig_selection_point = alt.selection_point

    def _legacy_selection_single(**kwargs):
        assert kwargs['on'] == 'mouseover'
        assert kwargs['empty'] == 'none'
        return orig_selection_point(name='nearest', on='pointerover',
                                    nearest=True, empty=False,
                                    fields=kwargs['fields'])

    monkeypatch.delattr(alt, 'selection_point')
    monkeypatch.setattr(alt, 'selection_single', _legacy_selection_single,
                        raising=False)
    monkeypatch.setattr(alt.Chart, 'add_selection', alt.Chart.add_params,
                        raising=False)
    legacy_chart = plot_altair({'data': {'f': frequencies, 'Z': Z}}, size=400)
    assert 'datasets' in json.loads(legacy_chart.to_json())
