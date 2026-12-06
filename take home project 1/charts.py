"""Chart generation and saving utilities for IPL Match Analyzer."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import matplotlib
import matplotlib.pyplot as plt

from analyzer import IPLAnalyzer

CHART_FILENAMES: tuple[str, str, str] = (
    "team_wins_bar.png",
    "toss_outcome_pie.png",
    "matches_per_season_line.png",
)


def _finalize_figure(fig: plt.Figure, save_path: Path, show: bool) -> Path:
    """Save a matplotlib figure to disk and optionally display it interactively."""
    save_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150, bbox_inches="tight")
    if show and matplotlib.get_backend().lower() != "agg":
        plt.show()
    plt.close(fig)
    return save_path


def plot_team_wins_bar(
    team_stats: Sequence[dict],
    output_dir: str | Path = "charts",
    show: bool = True,
) -> Path:
    """Generate and save a bar chart of total wins by each team."""
    teams = [row["Team"] for row in team_stats]
    wins = [row["Won"] for row in team_stats]

    fig, ax = plt.subplots(figsize=(12, 6))
    bars = ax.bar(teams, wins, color="#1f77b4", edgecolor="#103d5c", linewidth=0.8)

    ax.set_title("IPL Wins by Each Team", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Team", fontsize=11)
    ax.set_ylabel("Number of Wins", fontsize=11)
    ax.tick_params(axis="x", rotation=40)
    for label in ax.get_xticklabels():
        label.set_horizontalalignment("right")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    for bar, count in zip(bars, wins):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            str(count),
            ha="center",
            va="bottom",
            fontsize=9,
        )

    ax.set_ylim(0, max(wins, default=0) * 1.12)
    return _finalize_figure(fig, Path(output_dir) / CHART_FILENAMES[0], show)


def plot_toss_outcome_pie(
    toss_stats: dict,
    output_dir: str | Path = "charts",
    show: bool = True,
) -> Path:
    """Generate and save a pie chart showing whether the toss winner won or lost."""
    won_count = toss_stats["toss_winner_won"]
    lost_count = toss_stats["toss_winner_lost"]

    labels = [
        f"Toss Winner Won ({won_count})",
        f"Toss Winner Lost ({lost_count})",
    ]
    sizes = [won_count, lost_count]
    colors = ["#2ca02c", "#d62728"]

    fig, ax = plt.subplots(figsize=(7, 6))
    ax.pie(
        sizes,
        labels=labels,
        autopct="%1.2f%%",
        startangle=90,
        colors=colors,
        explode=(0.03, 0.0),
        wedgeprops={"edgecolor": "white", "linewidth": 1.2},
        textprops={"fontsize": 10},
    )
    ax.set_title(
        "Match Outcome for Toss Winners (Decided Matches)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )
    ax.axis("equal")
    return _finalize_figure(fig, Path(output_dir) / CHART_FILENAMES[1], show)


def plot_matches_per_season_line(
    season_stats: Sequence[dict],
    output_dir: str | Path = "charts",
    show: bool = True,
) -> Path:
    """Generate and save a line chart of matches played in each IPL season."""
    seasons = [row["Season"] for row in season_stats]
    matches = [row["Matches"] for row in season_stats]

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(
        seasons,
        matches,
        marker="o",
        color="#ff7f0e",
        linewidth=2.2,
        markersize=6,
    )

    ax.set_title("IPL Matches Played in Each Season", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Season", fontsize=11)
    ax.set_ylabel("Number of Matches", fontsize=11)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(True, linestyle="--", alpha=0.4)

    for season, count in zip(seasons, matches):
        ax.annotate(
            str(count),
            (season, count),
            textcoords="offset points",
            xytext=(0, 8),
            ha="center",
            fontsize=8.5,
        )

    ax.set_ylim(0, max(matches, default=0) * 1.15)
    return _finalize_figure(fig, Path(output_dir) / CHART_FILENAMES[2], show)


def generate_all_charts(
    analyzer: IPLAnalyzer,
    output_dir: str | Path = "charts",
    show: bool = True,
) -> list[Path]:
    """Generate, save, and optionally display all three required IPL charts."""
    team_stats = analyzer.get_team_performance()
    toss_stats = analyzer.get_toss_analysis()
    season_stats = analyzer.get_matches_per_season()

    saved_paths: list[Path] = [
        plot_team_wins_bar(team_stats, output_dir=output_dir, show=show),
        plot_toss_outcome_pie(toss_stats, output_dir=output_dir, show=show),
        plot_matches_per_season_line(season_stats, output_dir=output_dir, show=show),
    ]
    return saved_paths
