#!/usr/bin/env python3
"""Generate the principal figures used in the article."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def save(fig, outbase):
    fig.savefig(str(outbase) + ".png", dpi=300, bbox_inches="tight")
    fig.savefig(str(outbase) + ".svg", bbox_inches="tight")
    plt.close(fig)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixed", required=True)
    ap.add_argument("--best", required=True)
    ap.add_argument("--p368", required=True)
    ap.add_argument("--integrated", required=True)
    ap.add_argument("--path-summary", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    fixed = pd.read_csv(args.fixed)
    best = pd.read_csv(args.best)
    gw = pd.read_csv(args.p368)
    integrated = pd.read_csv(args.integrated)
    bins = pd.read_csv(args.path_summary)

    # Figure: VOACAP REL heatmap frequency × UTC
    piv = fixed.pivot_table(index="frequency_mhz", columns="utc", values="rel", aggfunc="mean")
    utc_order = [0,4,8,12,16,20]
    piv = piv.reindex(columns=utc_order)

    fig = plt.figure(figsize=(8.6,5.2))
    ax = fig.add_axes([0.12,0.15,0.78,0.76])
    im = ax.imshow(piv.values, aspect="auto", origin="lower")
    ax.set_xticks(range(len(utc_order))); ax.set_xticklabels(["00","04","08","12","16","20"])
    ax.set_yticks(range(len(piv.index))); ax.set_yticklabels([f"{x:.2f}" for x in piv.index])
    ax.set_xlabel("UTC"); ax.set_ylabel("Frequência (MHz)")
    ax.set_title("VOACAP — confiabilidade média por frequência e horário")
    cbar = fig.colorbar(im, ax=ax); cbar.set_label("REL média")
    save(fig, out/"Figura_REL_frequencia_UTC")

    # P.368 all frequencies by path distance
    fig = plt.figure(figsize=(9.5,5.7))
    ax = fig.add_axes([0.11,0.16,0.84,0.76])
    for f, grp in gw.groupby("frequency_mhz"):
        grp = grp.sort_values("path_km")
        ax.plot(grp["path_km"], grp["P_rx_dbm"], marker=".", linewidth=1.2, label=f"{f:.2f} MHz")
    ax.set_xlabel("Comprimento real Porto–Embarcação (km)")
    ax.set_ylabel("Potência recebida prevista pelo P.368/LFMF (dBm)")
    ax.set_title("Ground-wave sobre mar homogéneo — potência recebida por frequência")
    ax.legend(ncol=3, fontsize=8)
    save(fig, out/"Figura_P368_Prx_por_distancia_real")

    # P.368 3 MHz by distance bins
    fig = plt.figure(figsize=(9.2,5.5))
    ax = fig.add_axes([0.11,0.18,0.84,0.72])
    vals = bins["P368_3MHz_mean_Prx_dBm"]
    bars = ax.bar(range(len(bins)), vals)
    ax.set_xticks(range(len(bins))); ax.set_xticklabels(bins["path_bin_km"])
    ax.set_xlabel("Comprimento do enlace (km)")
    ax.set_ylabel("P.368: potência recebida média a 3 MHz (dBm)")
    ax.set_title("Ground-wave — redução da potência recebida com a distância")
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+1.0, f"{v:.1f}", ha="center", va="bottom", fontsize=8)
    save(fig, out/"Figura_P368_3MHz_por_faixa_distancia")

    # VOACAP REL by same distance bins
    fig = plt.figure(figsize=(9.2,5.5))
    ax = fig.add_axes([0.11,0.18,0.84,0.72])
    vals = 100 * bins["VOACAP_mean_best_REL"]
    bars = ax.bar(range(len(bins)), vals)
    ax.set_xticks(range(len(bins))); ax.set_xticklabels(bins["path_bin_km"])
    ax.set_xlabel("Comprimento do enlace (km)")
    ax.set_ylabel("VOACAP: REL média da melhor frequência (%)")
    ax.set_title("Sky-wave — confiabilidade prevista por comprimento do enlace")
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.8, f"{v:.1f}", ha="center", va="bottom", fontsize=8)
    save(fig, out/"Figura_VOACAP_REL_por_faixa_distancia")

    print(f"Figures written to {out}")

if __name__ == "__main__":
    main()
