"""Rebuild real analytical figures for the README; no Power BI impersonation."""

import argparse
from pathlib import Path
import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def build(root: Path) -> None:
    with duckdb.connect(str(root / "database/analytics.duckdb"), read_only=True) as c:
        monthly = c.execute(
            "SELECT month,gmv FROM mart_executive WHERE comparable_month ORDER BY month"
        ).fetchall()
        groups = c.execute(
            "SELECT delivery_group,average_review,reviewed_orders FROM analysis_cx_groups WHERE delivery_group<>'Unknown' ORDER BY average_review DESC"
        ).fetchall()
        pareto = c.execute(
            "SELECT seller_position,total_sellers,cumulative_gmv_share FROM analysis_pareto ORDER BY seller_position"
        ).fetchall()
    if len(monthly) < 8 or len(groups) != 2 or not pareto:
        raise ValueError("Insufficient observations for the documented figure contract")
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": "#183153",
            "text.color": "#183153",
        }
    )
    fig = plt.figure(figsize=(15, 9), facecolor="white")
    grid = fig.add_gridspec(2, 2, hspace=0.75, wspace=0.32, left=0.08, right=0.96, top=0.82, bottom=0.12)
    a = fig.add_subplot(grid[0, :])
    a.plot(
        [r[0] for r in monthly], [float(r[1]) / 1e6 for r in monthly], color="#2764B5", marker="o", lw=2, ms=4
    )
    a.set_title("GMV entregue: evolução dos meses comparáveis", loc="left", fontsize=14, pad=12)
    a.set_ylabel("R$ milhões")
    a.set_ylim(bottom=0)
    a.grid(axis="y", alpha=0.18)
    a.tick_params(axis="x", labelrotation=0)
    b = fig.add_subplot(grid[1, 0])
    labels = ["No prazo" if r[0] == "On time" else "Com atraso" for r in groups]
    bars = b.bar(labels, [r[1] for r in groups], color=["#2764B5", "#D08039"], width=0.55)
    b.set_ylim(0, 5)
    b.set_ylabel("Review médio (1–5)")
    b.set_title("Atraso está associado a reviews menores", loc="left", fontsize=13, pad=16)
    for bar, r in zip(bars, groups):
        b.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.12,
            f"{r[1]:.2f}\nn = {r[2]:,}",
            ha="center",
            fontsize=10,
        )
    b.grid(axis="y", alpha=0.18)
    b.set_axisbelow(True)
    d = fig.add_subplot(grid[1, 1])
    x = [r[0] / r[1] for r in pareto]
    y = [r[2] for r in pareto]
    d.plot(x, y, color="#2764B5", lw=2)
    cross = next(r for r in pareto if r[2] >= 0.8)
    d.axhline(0.8, color="#516273", linestyle="--", lw=1)
    d.scatter([cross[0] / cross[1]], [cross[2]], color="#D08039", zorder=3)
    d.text(0.36, 0.66, f"{cross[0]} de {cross[1]} sellers\ncobrem ≥80% do GMV", fontsize=11)
    d.set(
        xlim=(0, 1),
        ylim=(0, 1.03),
        xlabel="Parcela de sellers, por GMV decrescente",
        ylabel="Parcela acumulada do GMV",
    )
    d.xaxis.set_major_formatter(PercentFormatter(1))
    d.yaxis.set_major_formatter(PercentFormatter(1))
    d.set_title("Concentração comercial por seller", loc="left", fontsize=13, pad=16)
    fig.text(0.08, 0.94, "OLIST ANALYTICS PLATFORM", fontsize=21, weight="bold")
    fig.text(
        0.08,
        0.89,
        "Dados públicos históricos • GMV sem frete • Uma avaliação selecionada por pedido",
        fontsize=12,
        color="#516273",
    )
    fig.text(
        0.08,
        0.057,
        "Fonte: Olist / Kaggle. Tendência: fev/2017–jul/2018; CX e Pareto: todo o histórico entregue.\nFiguras calculadas em Python. Associação não demonstra causalidade. Metas sintéticas não são usadas nestes resultados.",
        fontsize=9,
        color="#516273",
    )
    output = root / "docs/assets"
    output.mkdir(parents=True, exist_ok=True)
    fig.savefig(output / "analytics_overview.png", dpi=120)
    fig.savefig(output / "analytics_overview.svg")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    build(parser.parse_args().root)
