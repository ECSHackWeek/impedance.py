import altair as alt
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


_MATPLOTLIB_COLORS = set('bgrcmykw')
_MATPLOTLIB_MARKERS = set('.,ov^<>12348spP*hH+xXDd|_')
_STYLE_KWARGS = frozenset(('linestyle', 'ls', 'marker', 'color', 'c'))


def _parse_fmt(fmt):
    """Parse a matplotlib format string into (linestyle, marker, color).

    Returns ``None`` if ``fmt`` is not a recognized matplotlib format string so
    that callers can delegate error handling directly to matplotlib.
    """
    if not isinstance(fmt, str):
        return None
    if fmt == '':
        return (None, None, None)
    if fmt not in ('0', '1') and mcolors.is_color_like(fmt):
        return (None, None, fmt)

    linestyle = None
    marker = None
    color = None
    i = 0
    n = len(fmt)
    while i < n:
        if fmt[i] == 'C' and i + 1 < n and fmt[i + 1].isdigit():
            if color is not None:
                return None
            j = i + 2
            while j < n and fmt[j].isdigit():
                j += 1
            color = fmt[i:j]
            i = j
        elif fmt[i:i + 2] in ('--', '-.'):
            if linestyle is not None:
                return None
            linestyle = fmt[i:i + 2]
            i += 2
        elif fmt[i] in ('-', ':', ' '):
            if linestyle is not None:
                return None
            linestyle = fmt[i]
            i += 1
        elif fmt[i] in _MATPLOTLIB_COLORS:
            if color is not None:
                return None
            color = fmt[i]
            i += 1
        elif fmt[i] in _MATPLOTLIB_MARKERS:
            if marker is not None:
                return None
            marker = fmt[i]
            i += 1
        else:
            return None

    # In matplotlib, a format string with a marker and no linestyle suppresses
    # the connecting line.
    if marker is not None and linestyle is None:
        linestyle = 'None'

    return linestyle, marker, color


def _plot_with_fmt(ax, x, y, fmt, **kwargs):
    """Plot ``(x, y)`` with ``fmt`` without redundant matplotlib warnings."""
    if not _STYLE_KWARGS.intersection(kwargs):
        return ax.plot(x, y, fmt, **kwargs)

    parsed = _parse_fmt(fmt)
    if parsed is None:
        return ax.plot(x, y, fmt, **kwargs)

    linestyle, marker, color = parsed
    plot_kwargs = dict(kwargs)
    if linestyle is not None and 'linestyle' not in plot_kwargs and (
            'ls' not in plot_kwargs):
        plot_kwargs['linestyle'] = linestyle
    if marker is not None and 'marker' not in plot_kwargs:
        plot_kwargs['marker'] = marker
    if color is not None and 'color' not in plot_kwargs and (
            'c' not in plot_kwargs):
        plot_kwargs['color'] = color
    return ax.plot(x, y, **plot_kwargs)


def plot_nyquist(Z, scale=1, units='Ohms', fmt='.-', ax=None, labelsize=20,
                 ticksize=14, **kwargs):
    """ Plots impedance as a Nyquist plot using matplotlib

        Parameters
        ----------
        Z: np.array of complex numbers
            impedance data
        scale: float
            the scale for the axes
        units: string
            units for :math:`Z(\\omega)`
        fmt: string
            format string passed to matplotlib (e.g. '.-' or 'o')
        ax: matplotlib.axes.Axes (optional)
            axes on which to plot the nyquist plot

        Other Parameters
        ----------------
        **kwargs : `matplotlib.pyplot.Line2D` properties, optional
            Used to specify line properties like linewidth, line color,
            marker color, and line labels.

        Returns
        -------
        ax: matplotlib.axes.Axes
    """
    Z = np.array(Z, dtype=complex)

    if ax is None:
        _, ax = plt.subplots()

    _plot_with_fmt(ax, np.real(Z), -np.imag(Z), fmt, **kwargs)

    # Make the axes square
    ax.set_aspect('equal')

    # Set the labels to -imaginary vs real
    ax.set_xlabel(r'$Z^{\prime}(\omega)$ ' +
                  '$[{}]$'.format(units), fontsize=labelsize)
    ax.set_ylabel(r'$-Z^{\prime\prime}(\omega)$ ' +
                  '$[{}]$'.format(units), fontsize=labelsize)

    # Make the tick labels larger
    ax.tick_params(axis='both', which='major', labelsize=ticksize)

    # Change the number of labels on each axis to five
    ax.locator_params(axis='x', nbins=5, tight=True)
    ax.locator_params(axis='y', nbins=5, tight=True)

    # Add a light grid
    ax.grid(visible=True, which='major', axis='both', alpha=.5)

    # Change axis units to 10**log10(scale) and resize the offset text
    limits = -np.log10(scale)
    if limits != 0:
        ax.ticklabel_format(style='sci', axis='both',
                            scilimits=(limits, limits))
    y_offset = ax.yaxis.get_offset_text()
    y_offset.set_size(18)
    t = ax.xaxis.get_offset_text()
    t.set_size(18)

    return ax


def plot_bode(f, Z, scale=1, units='Ohms', fmt='.-', axes=None, labelsize=20,
              ticksize=14, **kwargs):
    """ Plots impedance as a Bode plot using matplotlib

        Parameters
        ----------
        f: np.array of floats
            frequencies
        Z: np.array of complex numbers
            impedance data
        scale: float
            scale for the magnitude y-axis
        units: string
            units for :math:`|Z(\\omega)|`
        fmt: string
            format string passed to matplotlib (e.g. '.-' or 'o')
        axes: list of 2 matplotlib.axes.Axes (optional)
            axes on which to plot the bode plot

        Other Parameters
        ----------------
        **kwargs : `matplotlib.pyplot.Line2D` properties, optional
            Used to specify line properties like linewidth, line color,
            marker color, and line labels.

        Returns
        -------
        ax: matplotlib.axes.Axes
    """
    Z = np.array(Z, dtype=complex)

    if axes is None:
        _, axes = plt.subplots(nrows=2)

    ax_mag, ax_phs = axes

    _plot_with_fmt(ax_mag, f, np.abs(Z), fmt, **kwargs)
    _plot_with_fmt(ax_phs, f, -np.angle(Z, deg=True), fmt, **kwargs)

    # Set the y-axis labels
    ax_mag.set_ylabel(r'$|Z(\omega)|$ ' +
                      '$[{}]$'.format(units), fontsize=labelsize)
    ax_phs.set_ylabel(r'$-\phi_Z(\omega)$ ' + r'$[^o]$', fontsize=labelsize)

    for ax in axes:
        # Set the frequency axes title and make log scale
        ax.set_xlabel('f [Hz]', fontsize=labelsize)
        ax.set_xscale('log')

        # Make the tick labels larger
        ax.tick_params(axis='both', which='major', labelsize=ticksize)

        # Change the number of labels on each axis to five
        ax.locator_params(axis='y', nbins=5, tight=True)

        # Add a light grid
        ax.grid(visible=True, which='major', axis='both', alpha=.5)

    # Change axis units to 10**log10(scale) and resize the offset text
    limits = -np.log10(scale)
    if limits != 0:
        ax_mag.ticklabel_format(style='sci', axis='y',
                                scilimits=(limits, limits))
    y_offset = ax_mag.yaxis.get_offset_text()
    y_offset.set_size(18)

    return axes


def plot_altair(data_dict, size=400, background='#FFFFFF'):
    """ Plots impedance as an interactive Nyquist/Bode plot using altair

        Parameters
        ----------
        data_dict: dict
            dictionary with keys
            'f': frequencies
            'Z': impedance
            'fmt': {'-' for a line, else circles}
        size: int
            size in pixels of Nyquist height/width
        background: str
            hex color string for chart background (default = '#FFFFFF')

        Returns
        -------
        chart: altair.Chart
    """

    dfs = []
    for kind in data_dict.keys():
        f = data_dict[kind]['f']
        Z = data_dict[kind]['Z']
        fmt = data_dict[kind].get('fmt', 'o')

        dfs.append(pd.DataFrame({'f': f, 'z_real': Z.real, 'z_imag': Z.imag,
                                 'kind': kind, 'fmt': fmt}))

    Z_df = pd.concat(dfs, ignore_index=True)

    range_x = max(Z_df['z_real']) - min(Z_df['z_real'])
    range_y = max(-Z_df['z_imag']) - min(-Z_df['z_imag'])

    rng = max(range_x, range_y)

    min_x = min(Z_df['z_real'])
    max_x = min(Z_df['z_real']) + rng
    min_y = min(-Z_df['z_imag'])
    max_y = min(-Z_df['z_imag']) + rng

    use_altair_v5 = hasattr(alt, 'selection_point')
    if use_altair_v5:
        nearest = alt.selection_point(name='nearest', on='pointerover',
                                      nearest=True, empty=False, fields=['f'])
    else:
        nearest = alt.selection_single(on='mouseover', nearest=True,
                                       empty='none', fields=['f'])

    fmts = Z_df['fmt'].unique()
    nyquists, bode_mags, bode_phss = [], [], []
    if '-' in fmts:
        df = Z_df.groupby('fmt').get_group('-')

        nyquist = alt.Chart(df).mark_line().encode(
            x=alt.X('z_real:Q', axis=alt.Axis(title="Z' [Ω]"),
                    scale=alt.Scale(domain=[min_x, max_x],
                                    nice=False, padding=5)),
            y=alt.Y('neg_z_imag:Q', axis=alt.Axis(title="-Z'' [Ω]"),
                    scale=alt.Scale(domain=[min_y, max_y],
                                    nice=False, padding=5)),
            color='kind:N'
        ).properties(
            height=size,
            width=size
        ).transform_calculate(
            neg_z_imag='-datum.z_imag'
        )

        bode = alt.Chart(df).mark_line().encode(
            alt.X('f:Q', axis=alt.Axis(title="f [Hz]"),
                  scale=alt.Scale(type='log', nice=False)),
            color='kind:N'
        ).properties(
            width=size,
            height=size/2 - 25
        ).transform_calculate(
            mag="sqrt(pow(datum.z_real,2) + pow(datum.z_imag,2))",
            neg_phase="-(180/PI)*atan(datum.z_imag/datum.z_real)"
        )

        bode_mag = bode.encode(y=alt.Y('mag:Q',
                                       axis=alt.Axis(title="|Z| [Ω]")))
        bode_phs = bode.encode(y=alt.Y('neg_phase:Q',
                                       axis=alt.Axis(title="-ϕ [°]")))

        nyquists.append(nyquist)
        bode_mags.append(bode_mag)
        bode_phss.append(bode_phs)

    if 'o' in fmts:
        df = Z_df.groupby('fmt').get_group('o')

        nyquist_chart = alt.Chart(df).mark_circle().encode(
            x=alt.X('z_real:Q', axis=alt.Axis(title="Z' [Ω]"),
                    scale=alt.Scale(domain=[min_x, max_x],
                                    nice=False, padding=5)),
            y=alt.Y('neg_z_imag:Q', axis=alt.Axis(title="-Z'' [Ω]"),
                    scale=alt.Scale(domain=[min_y, max_y],
                                    nice=False, padding=5)),
            size=alt.condition(nearest, alt.value(80), alt.value(30)),
            color=alt.Color('kind:N', legend=alt.Legend(title='Legend'))
        )
        nyquist_chart = (nyquist_chart.add_params(nearest) if use_altair_v5
                         else nyquist_chart.add_selection(nearest))
        nyquist = nyquist_chart.properties(
            height=size,
            width=size
        ).transform_calculate(
            neg_z_imag='-datum.z_imag'
        ).interactive(name='nyquist_zoom')

        bode_chart = alt.Chart(df).mark_circle().encode(
            alt.X('f:Q', axis=alt.Axis(title="f [Hz]"),
                  scale=alt.Scale(type='log', nice=False)),
            size=alt.condition(nearest, alt.value(80), alt.value(30)),
            color='kind:N'
        )
        bode_chart = (bode_chart.add_params(nearest) if use_altair_v5
                      else bode_chart.add_selection(nearest))
        bode = bode_chart.properties(
            width=size,
            height=size/2 - 25
        ).transform_calculate(
            mag="sqrt(pow(datum.z_real,2) + pow(datum.z_imag,2))",
            neg_phase="-(180/PI)*atan(datum.z_imag/datum.z_real)"
        )

        bode_mag = bode.encode(
            y=alt.Y('mag:Q', axis=alt.Axis(title="|Z| [Ω]"))
        ).interactive(name='bode_mag_zoom')
        bode_phs = bode.encode(
            y=alt.Y('neg_phase:Q', axis=alt.Axis(title="-ϕ [°]"))
        ).interactive(name='bode_phs_zoom')

        nyquists.append(nyquist)
        bode_mags.append(bode_mag)
        bode_phss.append(bode_phs)

    full_bode = alt.layer(*bode_mags) & alt.layer(*bode_phss)

    return (full_bode | alt.layer(*nyquists)).configure(background=background)


def plot_residuals(ax, f, res_real, res_imag, fmt='.-', y_limits=(-5, 5),
                   **kwargs):
    """ Plots residuals from a validation method using matplotlib

        Parameters
        ----------
        ax: matplotlib.axes.Axes
            axes on which to plot the nyquist plot
        f: np.array of floats
            frequencies
        res_real: np.array of floats
            real component of Kramers-Kronig validation residuals
        res_imag: np.array of floats
            imaginary component of Kramers-Kronig validation residuals
        fmt: string
            format string passed to matplotlib (e.g. '.-' or 'o')
        y_limits: tuple
            limits of y-axis on residuals plot

        Other Parameters
        ----------------
        **kwargs : `matplotlib.pyplot.Line2D` properties, optional
            Used to specify line properties like linewidth, line color,
            marker color, and line labels.

        Returns
        -------
        ax: matplotlib.axes.Axes
    """

    _plot_with_fmt(ax, f, res_real*100, fmt, label=r'$\Delta_{\,\mathrm{Re}}$',
                   **kwargs)
    _plot_with_fmt(ax, f, res_imag*100, fmt, label=r'$\Delta_{\,\mathrm{Im}}$',
                   **kwargs)

    # Make x axis log scale
    ax.set_xscale('log')

    # Set the labels to delta vs f
    ax.set_ylabel('$\\Delta$ $(\\%)$', fontsize=14)
    ax.set_xlabel('$f$ [Hz]', fontsize=14)

    # Make the tick labels larger
    ax.tick_params(axis='both', which='major', labelsize=14)

    # Change the number of labels on y axis to four
    ax.locator_params(axis='y', nbins=4, tight=True)

    # Add a light grid
    ax.grid(visible=True, which='major', axis='both', alpha=.5)
    ax.legend(fontsize=14)

    ax.set_ylim(y_limits)
    ax.set_xlim(np.min(f), np.max(f))

    return ax
