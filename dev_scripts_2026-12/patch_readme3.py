
import pathlib
p = pathlib.Path.home()/"HexaborideStudy/NeutronCapture/README.txt"
s = p.read_text()
old = """A fit of sigma_eff to the sweeps gives 3869 +- 1.5 b (chi2/ndf = 158/179);
3840 b gives chi2 = 518. The 3840 b value has no refereed citation yet.
"""
new = """A fit of sigma_eff to the natural-boron undoped sweeps (CaB6, SrB6, BaB6;
90 points) gives 3869 +- 3 b (chi2/ndf = 80.6/89); 3840 b gives chi2 = 177.
Adding the three undoped 100% B-10 materials gives the same value,
3869.0 +- 1.5 b (chi2/ndf = 158/179). The 3840 b value has no refereed
citation yet.
"""
assert s.count(old) == 1
p.write_text(s.replace(old, new)); print("ok")
