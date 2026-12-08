
import re
A="/home/lnrdbaumer/HexaborideStudy/analysis/"
# hexdata: constant
s=open(A+"hexdata.py").read()
if "PIN_THRESHOLD_KEV" not in s:
    s=s.replace("MATERIALS      = ['CaB6', 'SrB6', 'BaB6']","# Reference threshold of the PracticalPIN sensor (agreed 2026-12-03): the value used by the\n# 10B-converter literature (McGregor 2003, Shultis & McGregor 2006, Alanazi 2026).\nPIN_THRESHOLD_KEV = 300\n\nMATERIALS      = ['CaB6', 'SrB6', 'BaB6']",1)
    open(A+"hexdata.py","w").write(s)
for f in ["plot_pin_barplot.py","plot_pin_efficiency.py","plot_pin_efficiency_combined.py"]:
    s=open(A+f).read()
    s=s.replace("(df['SensorEdep_keV'] > 100)","(df['SensorEdep_keV'] > PIN_THRESHOLD_KEV)")
    s=s.replace("at 100 keV","at 300 keV").replace("100 keV threshold","300 keV threshold")
    if "PIN_THRESHOLD_KEV" in s and "import PIN_THRESHOLD_KEV" not in s:
        s=s.replace("import matplotlib.pyplot as plt","import matplotlib.pyplot as plt\nfrom hexdata import PIN_THRESHOLD_KEV",1)
    open(A+f,"w").write(s); print(f, s.count("PIN_THRESHOLD_KEV"), s.count("100 keV"))
# make_summary
s=open(A+"make_summary.py").read()
s=s.replace("By default only the natural-boron materials are summarised (the 100% B-10\nmaterials are not used in the paper).","By default all 18 materials are summarised (natural boron, 100% B-10 and the Li-doped\nvariants of both); use --natural for the natural-boron materials only.")
s=s.replace("from hexdata import (COLUMNS, NATURAL_MATS, MATERIALS_ALL, NTUPLE_DIR, OUT_DIR,\n                     parse_thickness)","from hexdata import (COLUMNS, NATURAL_MATS, MATERIALS_ALL, NTUPLE_DIR, OUT_DIR,\n                     parse_thickness, PIN_THRESHOLD_KEV)")
s=s.replace("materials = MATERIALS_ALL if '--all' in sys.argv else NATURAL_MATS","materials = NATURAL_MATS if '--natural' in sys.argv else MATERIALS_ALL")
s=s.replace("                pe, pee = binom(int((d['SensorEdep_keV'] > 100).sum()), n)\n                row['pin_eff_gt100keV'] = pe\n                row['pin_eff_err'] = pee\n","                pe, pee = binom(int((d['SensorEdep_keV'] > 100).sum()), n)\n                row['pin_eff_gt100keV'] = pe\n                row['pin_eff_err'] = pee\n                p3, p3e = binom(int((d['SensorEdep_keV'] > PIN_THRESHOLD_KEV).sum()), n)\n                row['pin_eff_gt300keV'] = p3\n                row['pin_eff_gt300keV_err'] = p3e\n")
s=s.replace("                row['pin_eff_gt100keV'] = np.nan\n                row['pin_eff_err'] = np.nan\n","                row['pin_eff_gt100keV'] = np.nan\n                row['pin_eff_err'] = np.nan\n                row['pin_eff_gt300keV'] = np.nan\n                row['pin_eff_gt300keV_err'] = np.nan\n")
s=s.replace("Usage:\n    python make_summary.py [ntuple_dir] [output_csv] [--all]","Usage:\n    python make_summary.py [ntuple_dir] [output_csv] [--natural]")
open(A+"make_summary.py","w").write(s); print("make_summary", s.count("300keV"), s.count("--natural"))
