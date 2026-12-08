
import pathlib, re
A = pathlib.Path.home()/"HexaborideStudy/analysis"
def edit(name, subs, regex=()):
    p = A/name; s = p.read_text()
    for old, new in subs:
        assert s.count(old) == 1, (name, s.count(old), old[:60])
        s = s.replace(old, new)
    for pat, new, cnt in regex:
        s, n = re.subn(pat, new, s, flags=re.S)
        assert n == cnt, (name, pat, n, cnt)
    p.write_text(s); print("patched", name)

# ---- Pattern A: two-panel line plots -> one natural-boron panel ------------
for name, fig_old, fig_new in [
    ("plot_capture.py", "fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)", "fig, _ax = plt.subplots(1, 1, figsize=(8, 6))"),
    ("plot_direct_residual.py", "fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)", "fig, _ax = plt.subplots(1, 1, figsize=(8, 6))"),
    ("plot_escape.py", "fig, axes = plt.subplots(1, 2, figsize=(19.7, 10.5), sharey=True)  # ~50 cm wide", "fig, _ax = plt.subplots(1, 1, figsize=(11, 10.5))"),
    ("plot_pin_efficiency.py", "fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)", "fig, _ax = plt.subplots(1, 1, figsize=(8, 6))"),
    ("plot_products_to_readout.py", "fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)", "fig, _ax = plt.subplots(1, 1, figsize=(8, 6))"),
    ("plot_secondary_yield.py", "fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)", "fig, _ax = plt.subplots(1, 1, figsize=(8, 6))"),
]:
    subs = [(fig_old, fig_new + "\naxes = [_ax]   # natural boron only (100% B-10 is not used in the paper)"),
            ("zip(axes, [NATURAL_MATS, B10_MATS], titles)", "zip(axes, [NATURAL_MATS], titles)")]
    s = (A/name).read_text()
    if "for mat in NATURAL_MATS + B10_MATS:" in s:
        subs.append(("for mat in NATURAL_MATS + B10_MATS:", "for mat in NATURAL_MATS:"))
    edit(name, subs)

edit("plot_direct_residual.py", [("fig.suptitle('Direct-deposition residual \u2014 tight bound on H1', y=1.01)",
     "fig.suptitle('Identity residual FilmEdep - Alpha - Li7 - Other (bookkeeping check, not a physical bound)', y=1.01)")])

# ---- Pattern B: bar plots -> natural boron only -----------------------------
B10_TUPLE = (r",\s*'(?:Ca|Sr|Ba)B6_B10[A-Za-z0-9_]*'\)", ")", 9)
for name, loader, val in [("plot_capture_barplot.py", "load_capture", "cap"),
                          ("plot_readout_barplot.py", "load_readout", "val")]:
    subs = [("for i, (lbl, mat_nat, mat_b10) in enumerate(GROUPS):", "for i, (lbl, mat_nat) in enumerate(GROUPS):"),
            (f"    {val}_b10, err_b10 = {loader}(mat_b10, TARGET_T)\n", f"    {val}_b10, err_b10 = None, None   # 100% B-10 not used\n"),
            ("width  = 0.35\noffset = width / 2", "width  = 0.6\noffset = 0.0"),
            (f"tallest = max(({val}_b10 + (err_b10 or 0)) for _, _, _, {val}_b10, err_b10 in results\n              if {val}_b10 is not None)",
             f"tallest = max(({val}_nat + (err_nat or 0)) for _, {val}_nat, err_nat, _, _ in results\n              if {val}_nat is not None)"),
            ("    mpatches.Patch(color=COLOR_B10, label='100% $^{10}$B'),\n", ""),
            ("    mpatches.Patch(color='none', label='\\u00d7N = enrichment factor ($^{10}$B / natural)'),\n", ""),
            ("ncol=3, frameon=True", "ncol=1, frameon=True")]
    edit(name, subs, regex=[B10_TUPLE])

edit("plot_pin_barplot.py", [
    ("for i, (lbl, mat_nat, mat_b10) in enumerate(GROUPS):", "for i, (lbl, mat_nat) in enumerate(GROUPS):"),
    ("    val_b10, err_b10 = load_pin(mat_b10, TARGET_T)\n", "    val_b10, err_b10 = None, None   # 100% B-10 not used\n"),
    ("width  = 0.35\noffset = width / 2", "width  = 0.6\noffset = 0.0"),
    ("    mpatches.Patch(color=COLOR_B10, label='100% B-10'),\n", ""),
    ("for lbl, mat_nat, mat_b10 in GROUPS:", "for lbl, mat_nat in GROUPS:"),
    ("    v_b, _ = load_pin(mat_b10, TARGET_T)\n", "    v_b = None\n"),
], regex=[B10_TUPLE])

# ---- Pattern C: combined curves ---------------------------------------------
edit("plot_pin_efficiency_combined.py", [
    ("for mat in MATERIALS_ALL:\n    d = load_sweep(mat, 'PracticalPIN', extract)\n    if d is None:\n        continue\n    is_b10", "for mat in NATURAL_MATS:\n    d = load_sweep(mat, 'PracticalPIN', extract)\n    if d is None:\n        continue\n    is_b10"),
    ("print(\"\\nPeak efficiency (100 keV threshold):\")\nfor mat in MATERIALS_ALL:", "print(\"\\nPeak efficiency (100 keV threshold):\")\nfor mat in NATURAL_MATS:"),
], regex=[(r"fig\.legend\(handles=enrich_handles.*?frameon=False\)\n", "", 1)])
p = A/"plot_pin_efficiency_combined.py"; s = p.read_text()
s = re.sub(r"fig\.legend\(handles=enrich_handles.*?frameon=False\)\n", "", s, flags=re.S); p.write_text(s)

edit("plot_products_to_readout_merged.py", [
    ("from hexdata import (load_sweep, MATERIALS_ALL, COLORS,", "from hexdata import (load_sweep, NATURAL_MATS, COLORS,"),
    ("for mat in MATERIALS_ALL:\n    d = load_sweep(mat, 'FilmOnSi', extract)\n    if d is None:\n        continue\n    is_b10", "for mat in NATURAL_MATS:\n    d = load_sweep(mat, 'FilmOnSi', extract)\n    if d is None:\n        continue\n    is_b10"),
    ("print(\"\\nPeak of the trade-off curve:\")\nfor mat in MATERIALS_ALL:", "print(\"\\nPeak of the trade-off curve:\")\nfor mat in NATURAL_MATS:"),
])
p = A/"plot_products_to_readout_merged.py"; s = p.read_text()
s2 = re.sub(r"fig\.legend\(handles=enrich_handles.*?frameon=False\)\n", "", s, flags=re.S); assert s2 != s; p.write_text(s2)

edit("plot_pin_escape.py", [
    ("from hexdata import (load_sweep, B10_MATS, COLORS,", "from hexdata import (load_sweep, NATURAL_MATS, COLORS,"),
    ("for mat in B10_MATS:", "for mat in NATURAL_MATS:"),
    ("-- 100% $^{10}$B\\n'", "-- natural boron\\n'"),
])
print("all figure scripts patched")
