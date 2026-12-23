from pathlib import Path
import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle
from chart_style import resolve_style, label_fontsize, footer_left as house_footer_left


BG = "#F3F4F6"
PRIMARY = "#1F8FA8"
ACCENT = "#C44E52"
CONTEXT = "#D9D9D9"
SECONDARY = "#7A7A7A"
TEXT = "#111111"
SUBTEXT = "#555555"
WHITE = "#FFFFFF"


EDITORIAL_TYPES = {"relationship_tube", "route_zigzag", "route_longitude", "mode_clusters", "position_shift", "nightingale_rates", "hawkins_stripes", "minard_campaign", "palette_story"}


def _wrap(text, width, max_lines=2):
    lines = textwrap.wrap(str(text), width=width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(" .,;:") + "…"
    return "\n".join(lines)


def _add_header(fig, title, subtitle, explainer=None, config=None):
    """Shared header for bespoke geometry; social text stacks by measured height.

    Standard remains unchanged while social avoids fixed gaps and overlap.
    """
    social = (config or {}).get("render_profile") == "social_square"
    st = resolve_style(config or {})
    if social:
        def text_bottom(t):
            fig.canvas.draw()
            box = t.get_window_extent(renderer=fig.canvas.get_renderer())
            return fig.transFigure.inverted().transform((box.x0, box.y0))[1]

        header = fig.text(
            st["title_x"], st["title_y"], _wrap(title, 33, 2),
            ha="left", va="top", fontsize=st["title_fontsize"],
            fontweight="bold", color=TEXT, linespacing=1.05,
        )
        sub_y = text_bottom(header) - 0.025
        deck = fig.text(
            st["subtitle_x"], sub_y, _wrap(subtitle, 53, 2),
            ha="left", va="top", fontsize=st["subtitle_fontsize"],
            color=SUBTEXT, linespacing=1.16,
        )
        bottom = text_bottom(deck)
        if explainer:
            note = fig.text(
                st["subtitle_x"], bottom - 0.023, _wrap(explainer, 58, 2),
                ha="left", va="top", fontsize=13.5,
                color=SUBTEXT, linespacing=1.14,
            )
            bottom = text_bottom(note)
        return bottom - 0.026

    title_text = _wrap(title, 36, 2)
    title_lines = title_text.count("\\n") + 1
    fig.text(
        0.06, 0.95, title_text, ha="left", va="top",
        fontsize=25, fontweight="bold", color=TEXT, linespacing=1.02,
    )
    subtitle_y = 0.865 if title_lines == 1 else 0.805
    fig.text(
        0.06, subtitle_y, _wrap(subtitle, 72, 2),
        ha="left", va="top", fontsize=14, color=SUBTEXT, linespacing=1.20,
    )
    if explainer:
        fig.text(
            0.06, subtitle_y - 0.088, _wrap(explainer, 72, 2),
            ha="left", va="top", fontsize=12.5, color=SUBTEXT, linespacing=1.18,
        )
        return subtitle_y - 0.16
    return subtitle_y - 0.10


def _add_footer(fig, left, right, config=None):
    social = (config or {}).get("render_profile") == "social_square"
    st = resolve_style(config or {})
    if social:
        left = house_footer_left(config)
    fig.text(st["footer_left_x"] if social else 0.06, st["footer_y"] if social else 0.045, left, ha="left", va="bottom", fontsize=st["footer_fontsize"] if social else 9.5, color=SUBTEXT)
    fig.text(st["footer_right_x"] if social else 0.94, st["footer_y"] if social else 0.045, right, ha="right", va="bottom", fontsize=st["footer_fontsize"] if social else 9.5, color=SUBTEXT)


def _save(fig, repo_root, config):
    output_file = config.get("output_file", "output/chart.png")
    if "/" not in output_file:
        output_file = f"output/{output_file}"
    output_path = Path(repo_root) / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        output_path,
        dpi=config.get("dpi", 200),
        facecolor=fig.get_facecolor(),
    )
    plt.close(fig)
    print(f"Saved chart to {output_path}")
    return output_path


def render_route_zigzag(repo_root, config, rows):
    rows = sorted(rows, key=lambda r: int(r["sequence"]))
    if len(rows) != 10:
        raise ValueError("route_zigzag expects exactly 10 country rows.")

    fig = plt.figure(figsize=(8, 8), facecolor=BG)
    plot_top = _add_header(
        fig,
        config["title"],
        config["subtitle"],
        config.get("explainer"),
        config=config,
    )

    ax = fig.add_axes([0.04, 0.18, 0.92, max(0.46, plot_top - 0.18)])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    xs = np.linspace(0.06, 0.94, 10)
    ys = np.array([0.66 if i % 2 == 0 else 0.38 for i in range(10)])

    ax.hlines(
        0.52, 0.00, 1.00,
        color="#989898", linewidth=1.3, linestyles=(0, (4, 4)), zorder=1,
    )
    ax.plot(xs, ys, color=PRIMARY, linewidth=3.0, zorder=2)

    for i, (row, x, y) in enumerate(zip(rows, xs, ys), start=1):
        endpoint = i in (1, 10)
        node_color = ACCENT if endpoint else PRIMARY
        ax.scatter(
            [x], [y], s=1700,
            color=node_color, edgecolor=BG, linewidth=2.0, zorder=4,
        )
        ax.text(
            x, y, str(i),
            ha="center", va="center",
            fontsize=16.5, fontweight="bold", color=WHITE, zorder=5,
        )
        above = y > 0.52
        ax.text(
            x, y + (0.145 if above else -0.145),
            row["country"],
            ha="center", va="center",
            fontsize=13.5, color=TEXT,
            fontweight="bold" if endpoint else "normal",
        )

    bracket_y = 0.10
    continent_groups = [
        ("Africa", xs[0] - 0.035, xs[4] + 0.035),
        ("Australia", xs[5] - 0.035, xs[5] + 0.035),
        ("South America", xs[6] - 0.035, xs[9] + 0.035),
    ]
    for label, left, right in continent_groups:
        ax.plot([left, right], [bracket_y, bracket_y], color="#9A9A9A", linewidth=1.8)
        ax.plot([left, left], [bracket_y - 0.018, bracket_y + 0.018], color="#9A9A9A", linewidth=1.3)
        ax.plot([right, right], [bracket_y - 0.018, bracket_y + 0.018], color="#9A9A9A", linewidth=1.3)
        ax.text(
            (left + right) / 2, bracket_y - 0.06, label,
            ha="center", va="top", fontsize=13, color=SUBTEXT,
        )

    _add_footer(
        fig,
        config.get("footer_left", "Adam Green | coffeetableviz"),
        config.get("source_text", "Schematic: stops evenly spaced"),
        config=config,
    )
    return _save(fig, repo_root, config)


def _panel_x(longitude, panel):
    if panel == "Africa":
        lo, hi, x0, x1 = 15.0, 50.0, 0.055, 0.395
    elif panel == "Australia":
        lo, hi, x0, x1 = 116.0, 153.5, 0.445, 0.695
    elif panel == "South America":
        lo, hi, x0, x1 = -70.5, -44.0, 0.745, 0.955
    else:
        raise ValueError(f"Unsupported longitude panel: {panel}")
    frac = (float(longitude) - lo) / (hi - lo)
    return x0 + frac * (x1 - x0)


def render_route_longitude(repo_root, config, rows):
    rows = sorted(rows, key=lambda r: int(r["stop_order"]))
    social = config.get("render_profile", "standard") == "social_square"
    fig = plt.figure(figsize=(8, 8), facecolor=BG)
    _add_header(
        fig,
        config["title"],
        config["subtitle"],
        config.get("explainer"),
        config=config,
    )

    # Social version moves the dense route below the larger deck/explainer.
    ax = fig.add_axes([0.085, 0.185, 0.83, 0.57] if social else [0.00, 0.10, 1.00, 0.68])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    tropic = float(config.get("tropic_latitude", -23.4366))
    exaggeration = float(config.get("vertical_exaggeration", 3.0))
    y_base = 0.49
    y_scale = 0.0105 * exaggeration

    bracket_y = 0.22 if social else 0.15
    country_band_y = 0.12 if social else 0.055
    tick_y = 0.18 if social else 0.105
    panels = {
        "Africa": (0.055, 0.395),
        "Australia": (0.445, 0.695),
        "South America": (0.745, 0.955),
    }

    for panel, (x0, x1) in panels.items():
        ax.hlines(
            y_base, x0, x1,
            color="#999999", linewidth=1.2, linestyles=(0, (4, 4)), zorder=1,
        )
        ax.hlines(bracket_y, x0, x1, color="#999999", linewidth=1.2)
        ax.plot([x0, x0], [bracket_y-0.01, bracket_y+0.01], color="#999999", linewidth=1.1)
        ax.plot([x1, x1], [bracket_y-0.01, bracket_y+0.01], color="#999999", linewidth=1.1)
        ax.text(
            (x0 + x1) / 2, country_band_y, panel,
            ha="center", va="center",
            fontsize=13, color=SUBTEXT, fontweight="bold",
        )

    ax.text(0.420, bracket_y, "//", ha="center", va="center", fontsize=18, color="#9A9A9A")
    ax.text(0.720, bracket_y, "//", ha="center", va="center", fontsize=18, color="#9A9A9A")

    tick_defs = {
        "Africa": [(20, "20°E"), (40, "40°E")],
        "Australia": [(120, "120°E"), (140, "140°E")],
        "South America": [(-70, "70°W"), (-50, "50°W")],
    }
    for panel, ticks in tick_defs.items():
        for value, label in ticks:
            x = _panel_x(value, panel)
            ax.plot([x, x], [bracket_y, bracket_y-0.02], color="#999999", linewidth=1.0)
            ax.text(x, tick_y, label, ha="center", va="top", fontsize=11, color=SUBTEXT)

    grouped = {"Africa": [], "Australia": [], "South America": []}
    for row in rows:
        grouped[row["continent"]].append(row)

    point_xy = {}
    label_exclusions = set(config.get("label_exclusions", []))
    for panel, values in grouped.items():
        xs = [_panel_x(r["longitude"], panel) for r in values]
        ys = [y_base + (float(r["latitude"]) - tropic) * y_scale for r in values]
        ax.plot(xs, ys, color=PRIMARY, linewidth=2.4, zorder=3)
        ax.scatter(xs, ys, s=82, color=PRIMARY, edgecolor=BG, linewidth=0.9, zorder=4)

        for r, x, y in zip(values, xs, ys):
            point_xy[int(r["stop_order"])] = (x, y)

        # Full map detail stays in the web version. Social summarises by country.
        label_values = [] if social else [r for r in values if r["place"] not in label_exclusions]
        x0, x1 = panels[panel]
        if len(label_values) == 1:
            label_slots = [(x0 + x1) / 2]
        else:
            label_slots = np.linspace(x0 + 0.012, x1 - 0.012, len(label_values))

        value_lookup = {int(r["stop_order"]): (x, y) for r, x, y in zip(values, xs, ys)}
        for r, label_x in zip(label_values, label_slots):
            x, y = value_lookup[int(r["stop_order"])]
            label_y = 0.315
            ax.plot([x, label_x], [y - 0.01, label_y + 0.012], color="#A0A0A0", linewidth=0.7, zorder=2)
            ax.text(
                label_x, label_y, r["place"],
                ha="left", va="top", rotation=-90,
                fontsize=7.6, color=SUBTEXT,
            )

    country_rows = {}
    for row in rows:
        seq = int(row["country_sequence"])
        country_rows.setdefault(seq, row)

    panel_sequences = {
        "Africa": [1, 2, 3, 4, 5],
        "Australia": [6],
        "South America": [7, 8, 9, 10],
    }
    country_marker_x = {}
    for panel, sequences in panel_sequences.items():
        x0, x1 = panels[panel]
        if len(sequences) == 1:
            positions = [(x0 + x1) / 2]
        else:
            positions = np.linspace(x0 + 0.020, x1 - 0.020, len(sequences))
        for seq, marker_x in zip(sequences, positions):
            country_marker_x[seq] = marker_x

    for seq in range(1, 11):
        row = country_rows[seq]
        point_x = _panel_x(row["longitude"], row["continent"])
        point_y = y_base + (float(row["latitude"]) - tropic) * y_scale
        marker_x = country_marker_x[seq]
        marker_y = 0.82
        color = ACCENT if seq in (1, 10) else PRIMARY
        ax.plot(
            [marker_x, point_x], [marker_y - 0.045, point_y + 0.018],
            color="#A8A8A8", linewidth=0.75, zorder=1,
        )
        ax.scatter([marker_x], [marker_y], s=950, color=color, edgecolor=BG, linewidth=1.7, zorder=5)
        ax.text(
            marker_x, marker_y, str(seq),
            ha="center", va="center",
            fontsize=13.5, fontweight="bold", color=WHITE, zorder=6,
        )
        country_label_y = marker_y + (0.067 if seq % 2 else 0.102)
        if social and seq not in (1, 3, 5, 6, 7, 10):
            continue
        ax.text(
            marker_x, country_label_y, _wrap(row["country"], 10, 2),
            ha="center", va="bottom",
            fontsize=10 if social else 8.1, color=TEXT, linespacing=0.95,
            fontweight="bold" if seq in (1, 10) else "normal",
        )

    if social:
        fig.text(.09, .145, "Selected country labels · full route in the article",
                 color=SUBTEXT, fontsize=10, ha="left", va="center")

    _add_footer(
        fig,
        config.get("footer_left", "Adam Green | coffeetableviz"),
        config.get("source_text", "Positions approximate"),
        config=config,
    )
    return _save(fig, repo_root, config)


def _icon_circle(ax, x, y, size=2300):
    # scatter markers stay circular in display space even when the axes box is wide.
    ax.scatter([x], [y], s=size, color=PRIMARY, edgecolor="none", zorder=5)


def _wheel(ax, x, y, r=0.009):
    ax.add_patch(Circle((x, y), r, facecolor=WHITE, edgecolor="none", zorder=7))


def _draw_icon(ax, mode, x, y):
    white = WHITE
    # The mode-cluster axes are much wider than they are tall. Compress x offsets
    # so deterministic vector pictograms appear proportionate in display space.
    xscale = 0.58

    def X(dx):
        return x + dx * xscale

    if mode == "van":
        ax.add_patch(Rectangle((X(-0.038), y-0.016), 0.076*xscale, 0.036, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Rectangle((X(-0.029), y+0.002), 0.018*xscale, 0.013, facecolor=PRIMARY, edgecolor="none", zorder=8))
        ax.add_patch(Rectangle((X(-0.006), y+0.002), 0.018*xscale, 0.013, facecolor=PRIMARY, edgecolor="none", zorder=8))
        _wheel(ax, X(-0.024), y-0.020, 0.007)
        _wheel(ax, X(0.024), y-0.020, 0.007)
    elif mode == "car":
        ax.add_patch(Rectangle((X(-0.038), y-0.014), 0.076*xscale, 0.025, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Polygon([(X(-0.022),y+0.011),(X(-0.010),y+0.030),(X(0.018),y+0.030),(X(0.031),y+0.011)], closed=True, facecolor=white, edgecolor="none", zorder=7))
        _wheel(ax, X(-0.025), y-0.018, 0.007)
        _wheel(ax, X(0.025), y-0.018, 0.007)
    elif mode == "train":
        ax.add_patch(Rectangle((X(-0.030), y-0.030), 0.060*xscale, 0.066, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Rectangle((X(-0.020), y+0.010), 0.040*xscale, 0.015, facecolor=PRIMARY, edgecolor="none", zorder=8))
        ax.plot([X(-0.018),X(0.018)],[y-0.038,y-0.038],color=white,linewidth=2.0,zorder=8)
    elif mode == "road train":
        ax.add_patch(Rectangle((X(-0.044), y-0.014), 0.022*xscale, 0.026, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Rectangle((X(-0.018), y-0.012), 0.026*xscale, 0.024, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Rectangle((X(0.012), y-0.012), 0.026*xscale, 0.024, facecolor=white, edgecolor="none", zorder=7))
        for dx in (-0.034,-0.005,0.025):
            _wheel(ax, X(dx), y-0.019, 0.0065)
    elif mode == "helicopter":
        ax.add_patch(Ellipse((x, y), 0.060*xscale, 0.030, facecolor=white, edgecolor="none", zorder=7))
        ax.plot([X(-0.010),X(-0.010)],[y+0.015,y+0.038],color=white,linewidth=2.0,zorder=8)
        ax.plot([X(-0.045),X(0.045)],[y+0.038,y+0.038],color=white,linewidth=2.0,zorder=8)
        ax.plot([X(0.025),X(0.050)],[y+0.002,y+0.018],color=white,linewidth=3.0,zorder=8)
        ax.plot([X(-0.025),X(0.020)],[y-0.022,y-0.022],color=white,linewidth=2.0,zorder=8)
    elif mode == "plane":
        ax.add_patch(Polygon([
            (X(-0.048),y-0.006),(X(-0.010),y-0.006),(X(0.035),y-0.040),
            (X(0.043),y-0.035),(X(0.015),y-0.004),(X(0.050),y+0.006),
            (X(0.050),y+0.012),(X(0.012),y+0.009),(X(-0.012),y+0.040),
            (X(-0.020),y+0.036),(X(-0.010),y+0.008),(X(-0.048),y+0.008)
        ], closed=True, facecolor=white, edgecolor="none", zorder=7))
    elif mode == "boat":
        ax.add_patch(Polygon([(X(-0.040),y-0.005),(X(0.040),y-0.005),(X(0.026),y-0.030),(X(-0.028),y-0.030)], closed=True, facecolor=white, edgecolor="none", zorder=7))
        ax.add_patch(Rectangle((X(-0.012),y-0.002),0.025*xscale,0.024,facecolor=white,edgecolor="none",zorder=7))
        for yy in (y-0.038, y-0.047):
            ax.plot([X(-0.043),X(-0.020),X(0.003),X(0.026),X(0.045)],[yy,yy+0.004,yy,yy+0.004,yy],color=white,linewidth=1.5,zorder=8)
    elif mode == "horseback":
        ax.add_patch(Ellipse((X(-0.005),y),0.052*xscale,0.030,facecolor=white,edgecolor="none",zorder=7))
        ax.add_patch(Circle((X(0.028),y+0.018),0.014,facecolor=white,edgecolor="none",zorder=7))
        ax.plot([X(0.015),X(0.028)],[y+0.005,y+0.019],color=white,linewidth=4.0,zorder=8)
        for dx in (-0.020,-0.002,0.012):
            ax.plot([X(dx),X(dx-0.004)],[y-0.012,y-0.040],color=white,linewidth=2.2,zorder=8)
        ax.plot([X(-0.032),X(-0.048)],[y+0.005,y+0.022],color=white,linewidth=2.0,zorder=8)


def render_mode_clusters(repo_root, config, rows):
    counts = {}
    modes = {}
    for row in rows:
        family = str(row["transport_family"])
        counts[family] = int(row["family_count"])
        modes.setdefault(family, []).append(str(row["mode"]))

    order = ["Ground", "Air", "Water", "Animal"]
    expected = {"Ground": 4, "Air": 2, "Water": 1, "Animal": 1}
    if any(counts.get(k) != v for k, v in expected.items()):
        raise ValueError("mode_clusters expects Ground=4, Air=2, Water=1, Animal=1.")

    fig = plt.figure(figsize=(8, 8), facecolor=BG)
    plot_top = _add_header(fig, config["title"], config["subtitle"], config=config)

    ax = fig.add_axes([0.03, 0.18, 0.94, max(0.46, plot_top - 0.16)])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    centres = {"Ground": 0.16, "Air": 0.43, "Water": 0.68, "Animal": 0.88}
    group_r = {"Ground": 0.165, "Air": 0.140, "Water": 0.118, "Animal": 0.118}
    group_y = 0.44

    connector_y = 0.44
    ax.plot(
        [0.26, 0.33, 0.53, 0.58, 0.78, 0.80],
        [connector_y, connector_y+0.04, connector_y, connector_y+0.04, connector_y, connector_y+0.04],
        color=PRIMARY, linewidth=2.0, linestyle=(0, (3, 3)), zorder=1,
    )
    for nx in (0.33, 0.58, 0.80):
        ax.scatter([nx], [connector_y+0.04], s=230, color=PRIMARY, zorder=2)

    for family in order:
        cx = centres[family]
        r = group_r[family]
        ax.text(cx, 0.88, family, ha="center", va="center", fontsize=16, fontweight="bold", color=TEXT)
        ax.scatter([cx], [0.77], s=1500, color=ACCENT, edgecolor=BG, linewidth=1.6, zorder=6)
        ax.text(cx, 0.77, str(counts[family]), ha="center", va="center", fontsize=19, fontweight="bold", color=WHITE, zorder=7)
        bg_sizes = {"Ground": 25500, "Air": 19000, "Water": 13500, "Animal": 13500}
        ax.scatter([cx], [group_y], s=bg_sizes[family], color="#DDEFF2", edgecolor="none", alpha=0.72, zorder=0)

        family_modes = modes[family]
        if family == "Ground":
            positions = [(cx-0.060,0.57),(cx+0.060,0.57),(cx-0.060,0.30),(cx+0.060,0.30)]
        elif family == "Air":
            positions = [(cx,0.57),(cx,0.30)]
        else:
            positions = [(cx,0.43)]

        for mode, (mx,my) in zip(family_modes, positions):
            _icon_circle(ax, mx, my)
            _draw_icon(ax, mode, mx, my)
            ax.text(mx, my-0.085, mode, ha="center", va="top", fontsize=10.3, color=TEXT)

    _add_footer(
        fig,
        config.get("footer_left", "Adam Green | coffeetableviz"),
        config.get("source_text", "Source: Simon Reeve official site"),
        config=config,
    )
    return _save(fig, repo_root, config)



def render_position_shift(repo_root, config, rows):
    """Shared CHART_CONFIG-backed start/finish comparison.

    All values are from the supplied rows; no race data are hard-coded.
    """
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    expected={"race","starting_grid","classified_finish","net_positions_gained"}
    if not rows or not expected.issubset(rows[0]):
        raise ValueError(f"position_shift requires: {sorted(expected)}")
    for row in rows:
        a,b,g=(int(row[k]) for k in ("starting_grid","classified_finish","net_positions_gained"))
        if a-b!=g:
            raise ValueError(f"Net gains mismatch for {row['race']}")
    rows=sorted(rows,key=lambda r:-int(r["net_positions_gained"]))
    social=config.get("render_profile")=="social_square"
    st=resolve_style(config)
    fig=plt.figure(figsize=(8,8),facecolor=BG)
    _add_header(fig,config["title"],config["subtitle"],config=config)
    ax=fig.add_axes([.43,.235,.44,.455], facecolor=BG)  # match canvas, no white plot card
    ax.set_xlim(20.5,.5)
    ax.set_ylim(-.5,len(rows)-.5)
    ax.invert_yaxis()
    for sp in ax.spines.values():sp.set_visible(False)
    ax.set_yticks([])
    ax.set_xticks([20,15,10,5,1])
    ax.set_xticklabels(["P20","P15","P10","P5","P1"],fontsize=st["tick_label_fontsize"])
    ax.tick_params(axis="x",length=0,pad=8,colors=SUBTEXT)
    ax.grid(axis="x",color="#D9D9D9",linewidth=.8)
    focus_name=config.get("focus_item","São Paulo · 2024")
    for i,row in enumerate(rows):
        start=int(row["starting_grid"]);finish=int(row["classified_finish"])
        focus=(row["race"]==focus_name)
        col=ACCENT if focus else PRIMARY
        ax.plot([start,finish],[i,i],color=ACCENT if focus else "#B7C4CC",
                lw=5.1 if focus else 3.7,solid_capstyle="round",zorder=2)
        ax.scatter([start],[i],s=85,color="#A8B5BE",edgecolor=BG,linewidth=1,zorder=3)
        ax.scatter([finish],[i],s=136 if focus else 95,color=col,edgecolor=BG,linewidth=1,zorder=4)
    fig.canvas.draw()
    for i,row in enumerate(rows):
        focus=(row["race"]==focus_name)
        start=int(row["starting_grid"]);finish=int(row["classified_finish"])
        gain=int(row["net_positions_gained"])
        y_fig=fig.transFigure.inverted().transform(ax.transData.transform((10,i)))[1]
        fig.text(.328,y_fig,row["race"],ha="right",va="center",
                 color=ACCENT if focus else TEXT,fontsize=12.6 if social else 11.5,
                 fontweight="bold" if focus else "normal")
        fig.text(.414,y_fig,f"+{gain}",ha="right",va="center",
                 color=ACCENT if focus else TEXT,fontsize=13.3 if social else 12.0,
                 fontweight="bold")
        ax.annotate(f"P{start}",(start,i),xytext=(0,8),textcoords="offset points",
                    ha="center",va="bottom",fontsize=10.3 if social else 9.0,color=SUBTEXT)
        ax.annotate(f"P{finish}",(finish,i),xytext=(-2,-11),textcoords="offset points",
                    ha="right",va="top",fontsize=10.7 if social else 9.5,color=ACCENT if focus else PRIMARY)
    fig.text(.09,.171,"Grey: starting grid   ·   Blue/red: classified finish",
             color=SUBTEXT,fontsize=11.4 if social else 10.5)
    fig.text(.09,.133,"Net change is not overtakes. "+config.get("source_text",""),
             color=SUBTEXT,fontsize=10.0)
    _add_footer(fig,config.get("footer_left","Adam Green | coffeetableviz"),
                config.get("footer_right","SHORTS IN SPORTS"),config=config)
    return _save(fig,repo_root,config)

def render_editorial_schematic(repo_root, config, rows, columns=None):
    chart_type = config.get("chart_type")
    if chart_type == "relationship_tube":
        from editorial_relationship_tube import render_relationship_tube
        return render_relationship_tube(repo_root, config, rows, _add_header, _add_footer, _save)
    if chart_type == "palette_story":
        from editorial_palette import render_palette_story
        return render_palette_story(repo_root, config, rows, _add_header, _add_footer, _save)
    if chart_type == "route_zigzag":
        return render_route_zigzag(repo_root, config, rows)
    if chart_type == "route_longitude":
        return render_route_longitude(repo_root, config, rows)
    if chart_type == "mode_clusters":
        return render_mode_clusters(repo_root, config, rows)
    if chart_type == "position_shift":
        return render_position_shift(repo_root, config, rows)
    if chart_type == "nightingale_rates":
        from editorial_nightingale import render_nightingale_rates
        return render_nightingale_rates(repo_root, config, rows)
    if chart_type == "hawkins_stripes":
        from editorial_hawkins import render_hawkins_stripes
        return render_hawkins_stripes(repo_root, config, rows)
    if chart_type == "minard_campaign":
        from editorial_minard import render_minard_campaign
        return render_minard_campaign(repo_root, config, rows)
    raise ValueError(f"Unsupported editorial schematic chart_type: {chart_type}")
