
import pathlib
A = pathlib.Path.home()/"HexaborideStudy/analysis"
for n in ["plot_capture_barplot.py","plot_readout_barplot.py"]:
    s=(A/n).read_text(); assert s.count("ax.set_ylim(0, tallest * 1.9)")==1
    (A/n).write_text(s.replace("ax.set_ylim(0, tallest * 1.9)","ax.set_ylim(0, tallest * 1.6)")); print(n)
n="plot_pin_barplot.py"; s=(A/n).read_text()
old="for xpos, metal in zip([1.0, 4.0, 7.0]"
assert s.count(old)==1
s=s.replace(old,"ax.set_ylim(0, ax.get_ylim()[1] * 1.12)   # headroom for group labels\n"+old)
old2="ax.legend(handles=legend, fontsize=9)\n"; assert s.count(old2)==1
s=s.replace(old2,"# legend removed: single series (natural boron) is stated in the title\n")
old3="'25 meV neutrons, 100 keV threshold')"; assert s.count(old3)==1
s=s.replace(old3,"'natural boron (19.9% $^{10}$B), 25 meV neutrons, 100 keV threshold')")
(A/n).write_text(s); print(n)
