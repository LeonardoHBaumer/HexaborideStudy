
import pathlib, sys
home = pathlib.Path.home() / "HexaborideStudy"
# hexdata.py: add column 18
p = home / "analysis/hexdata.py"; s = p.read_text()
old = "    'Li7ThroughStack',   # 17\n]"
assert s.count(old) == 1
new = ("    'Li7ThroughStack',   # 17\n"
       "    'Gamma478Interacted',# 18  counted 478 keV gammas that interacted in the film\n"
       "                         #     (absent in CSVs from before the gamma-counting fix)\n]")
p.write_text(s.replace(old, new))
# README: output columns
p = home / "NeutronCapture/README.txt"; s = p.read_text()
old = "One CSV row per event, 16 columns:"
assert s.count(old) == 1
s = s.replace(old, "One CSV row per event, 19 columns:")
old = "    15  Gamma478Escaped      478 keV gammas that left the film unscattered\n"
assert s.count(old) == 1
new = ("    15  Gamma478Escaped      478 keV gammas that left the film unscattered\n"
       "                             (applied only to gammas counted in column 8)\n"
       "    16  AlphaThroughStack    Alphas that crossed the front stack into ActiveSi\n"
       "                             (PracticalPIN only)\n"
       "    17  Li7ThroughStack      Li-7 that crossed the front stack into ActiveSi\n"
       "                             (PracticalPIN only)\n"
       "    18  Gamma478Interacted   Counted 478 keV gammas that interacted at least once\n"
       "                             inside the film (any step ending in a process other\n"
       "                             than Transportation, Rayleigh included)\n\n"
       "Column 8 counts the gamma at birth, using its energy at the pre-step point of\n"
       "its first step, so gammas that interact in that step are included. CSVs\n"
       "produced before this fix (18 columns) used the post-step energy and lost\n"
       "those gammas: their Gamma478 and Gamma478Escaped columns are not comparable.\n")
p.write_text(s.replace(old, new))
print("hexdata.py and README.txt updated")
