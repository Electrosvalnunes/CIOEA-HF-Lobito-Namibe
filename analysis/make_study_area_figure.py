#!/usr/bin/env python3
"""Create the schematic study-area geometry figure from the 90-geometry integrated table."""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib.pyplot as plt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--integrated", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    df = pd.read_csv(args.integrated)
    pts = []
    for _, r in df.iterrows():
        pts.append((r["tx_label"], r["tx_lat"], r["tx_lon"]))
        pts.append((r["rx_label"], r["rx_lat"], r["rx_lon"]))
    pts = pd.DataFrame(pts, columns=["label","lat","lon"]).drop_duplicates()

    fig = plt.figure(figsize=(7.2,6.0))
    ax = fig.add_axes([0.12,0.12,0.82,0.80])

    for _, r in df.iterrows():
        ax.plot([r["tx_lon"],r["rx_lon"]],[r["tx_lat"],r["rx_lat"]], linewidth=0.35, alpha=0.22)

    ax.scatter(pts["lon"], pts["lat"], s=14)

    for key in ["Namibe","Lobito"]:
        sel = pts[pts["label"].astype(str).str.contains(key, case=False, na=False)]
        if not sel.empty:
            rr = sel.iloc[0]
            ax.scatter([rr["lon"]],[rr["lat"]],s=80,marker="*")
            ax.text(rr["lon"]+0.03,rr["lat"]+0.03,f"Porto do {key}",fontsize=9)

    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")
    ax.set_title("Representação esquemática das geometrias marítimas Lobito–Namibe")
    ax.grid(True, linewidth=0.35, alpha=0.3)

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(out)

if __name__ == "__main__":
    main()
