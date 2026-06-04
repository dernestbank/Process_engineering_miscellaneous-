import pandas as pd
from pathlib import Path
p=Path(r"D:\obsidian_notes\Course-notes\_Projects\01_Process_Engineering\04_pem-electrolyzer-test-analytics\data\processed\h2_char_gc_rows.csv")
d=pd.read_csv(p)
d["j_A_cm2"]=d["I in mA"]/1000/4
print(d.groupby("experiment").agg(rows=("j_A_cm2","size"),jmin=("j_A_cm2","min"),jmax=("j_A_cm2","max"),h2min=("H2_corrected in vol.%","min"),h2max=("H2_corrected in vol.%","max")).to_string())
print("\nRounded current-density counts:")
print(d.assign(jr=d["j_A_cm2"].round(2)).groupby(["experiment","jr"]).size().to_string())
