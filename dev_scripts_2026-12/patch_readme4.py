
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
old = """Most scripts produce two-panel figures: left panel for natural boron,
right panel for 100% B-10 (not used in the paper). plot_gamma_branch.py is
the exception: three panels, natural boron only. Line style encodes dopant:
solid = undoped, dotted = 1.0 at% Li, dash-dot = 2.5 at% Li.
"""
new = """All figure scripts plot natural boron only (the 100% B-10 materials are not
used in the paper and are no longer drawn). plot_gamma_branch.py has three
panels; the others have one. Line style encodes dopant: solid = undoped,
dotted = 1.0 at% Li, dash-dot = 2.5 at% Li. In the *_combined.py figures the
open markers carry no meaning (leftover from the removed enrichment legend).

make_summary.py
    Builds analysis/summary_all.csv (one row per material x geometry x
    thickness) from output/ntuple. Natural-boron materials only; --all adds
    the 100% B-10 materials. Includes gamma478_interacted_frac (column 18 of
    the ntuple) and mean_other_edep_per_capture_keV.
"""
assert s.count(old) == 1
p.write_text(s.replace(old, new)); print("README ok")
