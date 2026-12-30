"""Generate portfolio-ready figures and a human-readable evaluation summary."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from .data import dataset,LABELS

def make(output=Path("results")):
    r=json.loads((output/"metrics.json").read_text())
    base=json.loads((output/"baseline_metrics.json").read_text())
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10})
    names=["OK","Missing hole","Offset hole","Scratch"]
    fig,axes=plt.subplots(2,4,figsize=(10,5),facecolor="#f6f8fa")
    for i,split in enumerate(["final_test","final_shift"]):
        images,y=dataset(split,5)
        for j,c in enumerate(LABELS):
            ax=axes[i,j]; ax.imshow(images[np.flatnonzero(y==c)[0]],cmap="gray",vmin=0,vmax=255)
            ax.set_title(names[j] if i==0 else "",fontweight="bold");ax.set_xticks([]);ax.set_yticks([])
            if j==0:ax.set_ylabel("Nominal" if i==0 else "Shifted")
    fig.suptitle("Synthetic visual inspection | washer components",fontsize=14,fontweight="bold")
    fig.tight_layout();fig.savefig(output/"sample_grid.png",dpi=140,bbox_inches="tight");plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(10,4.6),facecolor="#f6f8fa")
    for a,(split,title) in zip(ax,[("final_test","Nominal test"),("final_shift","Shifted test")]):
        cm=np.array(r["evaluation"][split]["quality_policy"]["confusion_matrix"])
        a.imshow(cm,cmap="Blues",vmin=0,vmax=cm.max())
        for i in range(4):
            for j in range(4):a.text(j,i,str(cm[i,j]),ha="center",va="center",color="white" if cm[i,j]>cm.max()*.55 else "#172b4d")
        a.set(xticks=range(4),yticks=range(4),xticklabels=names,yticklabels=names,title=title,xlabel="Predicted",ylabel="Actual")
        a.tick_params(axis="x",rotation=30)
    fig.tight_layout();fig.savefig(output/"confusion_matrices.png",dpi=150,bbox_inches="tight");plt.close(fig)
    rows=[]
    for version,report in [("Baseline",base),("Augmented",r)]:
        for name,e in report["evaluation"].items():
            m=e["quality_policy"]
            rows.append(f"| {version} | {name} | {m['n']} | {m['accuracy']:.2%} | {m['defect_escape_rate']:.2%} | {m['false_reject_rate']:.2%} |")
    (output/"REPORT.md").write_text("# Evaluation report\n\nPolicy results on disjoint procedural splits. The second round uses new test seeds; comparisons are indicative, not paired.\n\n| Model round | Split | N | Accuracy | Defect escape | False reject |\n|---|---|---:|---:|---:|---:|\n"+"\n".join(rows)+"\n\nSelected model: `"+r["selected"]+"`. OK threshold: "+str(r["selected_threshold"])+".\n\n![Confusion matrices](confusion_matrices.png)\n\nAll images are procedural; real photos, production rates and safety requirements have not been evaluated.\n")

if __name__=="__main__":make()
