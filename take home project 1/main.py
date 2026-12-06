"""Interactive CLI entry point for IPL Match Analyzer."""

from __future__ import annotations

import csv
from pathlib import Path

from analyzer import IPLAnalyzer
from charts import generate_all_charts

MENU_OPTIONS: tuple[tuple[int, str], ...] = (
    (1, "Dataset overview"),
    (2, "Team performance"),
    (3, "Toss analysis"),
    (4, "Venue analysis"),
    (5, "Top Player of the Match winners"),
    (6, "Head-to-head record"),
    (7, "Show charts"),
    (8, "Save report"),
    (0, "Exit"),
)


def print_menu() -> None:
    """Display the main menu options."""
    print("\nIPL MATCH ANALYZER")
    for number, label in MENU_OPTIONS:
        print(f"{number}. {label}")


def display_dataset_overview(analyzer: IPLAnalyzer) -> None:
    """Print dataset shape, schema, missing values, and seasons covered."""
    overview = analyzer.get_dataset_overview()
    print("\n--- Dataset Overview ---")
    print(f"Total rows: {overview['total_rows']}")
    print(f"Total columns: {overview['total_columns']}")
    print(f"Decided matches (with winner): {overview['decided_matches']}")
    print(f"No-result matches (excluded from Win%): {overview['no_result_matches']}")
    print(f"Seasons covered ({len(overview['seasons_covered'])}): {', '.join(overview['seasons_covered'])}")
    print(f"Raw season labels: {', '.join(overview['raw_seasons'])}")

    print("\nColumns, Data Types, and Missing Values (Raw Dataset):")
    print(f"{'Column':<20} {'Data Type':<12} {'Missing Values':>15}")
    print("-" * 49)
    for col in overview["column_names"]:
        dtype = overview["dtypes"][col]
        missing = overview["missing_values"][col]
        print(f"{col:<20} {dtype:<12} {missing:>15}")


def display_team_performance(analyzer: IPLAnalyzer) -> None:
    """Print formatted team performance table."""
    stats = analyzer.get_team_performance()
    print("\n--- Team Performance (Sorted by Wins / Win%) ---")
    print(f"{'Team':<30} {'Played':>8} {'Won':>8} {'Win%':>9}")
    print("-" * 58)
    for row in stats:
        print(
            f"{row['Team']:<30} {row['Played']:>8} {row['Won']:>8} {row['Win%']:>8.2f}%"
        )
    print("\nNote: No-result matches with no winner are excluded from Played and Win%.")


def display_toss_analysis(analyzer: IPLAnalyzer) -> None:
    """Print toss winner vs match winner statistics."""
    toss = analyzer.get_toss_analysis()
    print("\n--- Toss Analysis ---")
    print(f"Matches with a winner: {toss['matches_with_winner']}")
    print(f"Toss winner won the match: {toss['toss_winner_won']}")
    print(f"Toss winner lost the match: {toss['toss_winner_lost']}")
    print(f"Toss winner win percentage: {toss['toss_winner_win_pct']:.2f}%")


def display_venue_analysis(analyzer: IPLAnalyzer) -> None:
    """Prompt for a venue name and display batting-first vs fielding-first win stats."""
    venue_input = input("Enter venue name (partial or full): ").strip()
    try:
        stats = analyzer.get_venue_analysis(venue_input)
    except ValueError:
        print("Venue not found. Please try again.")
        venues = analyzer.get_available_venues()
        print(f"Available venues ({len(venues)}):")
        for venue in venues:
            print(f"  - {venue}")
        return

    print(f"\n--- Venue Analysis: {stats['venue']} ---")
    print(f"Matches with a winner: {stats['matches_with_winner']}")
    print(
        f"Won batting first: {stats['won_batting_first']} "
        f"({stats['won_batting_first_pct']:.2f}%)"
    )
    print(
        f"Won fielding first: {stats['won_fielding_first']} "
        f"({stats['won_fielding_first_pct']:.2f}%)"
    )


def display_top_players(analyzer: IPLAnalyzer) -> None:
    """Print top 10 Player of the Match award winners."""
    top_players = analyzer.get_top_players_of_match(top_n=10)
    print("\n--- Top 10 Player of the Match Winners ---")
    print(f"{'Rank':<6} {'Player':<28} {'Awards':>8}")
    print("-" * 44)
    for entry in top_players:
        print(f"{entry['Rank']:<6} {entry['Player']:<28} {entry['Awards']:>8}")


def display_head_to_head(analyzer: IPLAnalyzer) -> None:
    """Prompt for two team names and display head-to-head statistics."""
    team1_input = input("Enter first team name: ").strip()
    try:
        team1 = analyzer.resolve_team_name(team1_input)
    except ValueError:
        print("Team not found. Please try again.")
        print("Available teams:")
        for team in analyzer.get_available_teams():
            print(f"  - {team}")
        return

    team2_input = input("Enter second team name: ").strip()
    try:
        team2 = analyzer.resolve_team_name(team2_input)
    except ValueError:
        print("Team not found. Please try again.")
        print("Available teams:")
        for team in analyzer.get_available_teams():
            print(f"  - {team}")
        return

    try:
        record = analyzer.get_head_to_head(team1, team2)
    except ValueError as err:
        print(str(err))
        return

    print(f"\n--- Head-to-Head: {record['team1']} vs {record['team2']} ---")
    print(f"Matches played: {record['matches_played']}")
    print(f"{record['team1']} won: {record['team1_won']}")
    print(f"{record['team2']} won: {record['team2_won']}")
    print(f"No result: {record['no_result']}")


def display_charts(analyzer: IPLAnalyzer) -> None:
    """Generate, save, and display the three IPL charts."""
    saved_paths = generate_all_charts(analyzer, output_dir="charts", show=True)
    print("\n--- Charts Generated ---")
    for path in saved_paths:
        print(f"Saved: {path.as_posix()}")


def _write_text_report(analyzer: IPLAnalyzer, target_path: Path) -> None:
    """Write a complete human-readable summary report to a text file."""
    summary = analyzer.build_full_summary()
    overview = summary["overview"]
    toss = summary["toss_analysis"]

    lines: list[str] = [
        "============================================================",
        "                  IPL MATCH ANALYZER REPORT                 ",
        "============================================================",
        "",
        "1. DATASET OVERVIEW",
        f"Total rows: {overview['total_rows']}",
        f"Total columns: {overview['total_columns']}",
        f"Decided matches (with winner): {overview['decided_matches']}",
        f"No-result matches (excluded from Win%): {overview['no_result_matches']}",
        f"Seasons covered ({len(overview['seasons_covered'])}): {', '.join(overview['seasons_covered'])}",
        f"Column names: {', '.join(overview['column_names'])}",
        "",
        "Missing values (raw dataset):",
    ]
    for col in overview["column_names"]:
        lines.append(
            f"  - {col} ({overview['dtypes'][col]}): {overview['missing_values'][col]} missing"
        )

    lines.extend(
        [
            "",
            "2. TEAM PERFORMANCE (Sorted by Wins / Win%)",
            f"{'Team':<30} {'Played':>8} {'Won':>8} {'Win%':>9}",
            "-" * 58,
        ]
    )
    for row in summary["team_performance"]:
        lines.append(
            f"{row['Team']:<30} {row['Played']:>8} {row['Won']:>8} {row['Win%']:>8.2f}%"
        )

    lines.extend(
        [
            "",
            "3. TOSS ANALYSIS",
            f"Matches with a winner: {toss['matches_with_winner']}",
            f"Toss winner won the match: {toss['toss_winner_won']}",
            f"Toss winner lost the match: {toss['toss_winner_lost']}",
            f"Toss winner win percentage: {toss['toss_winner_win_pct']:.2f}%",
            "",
            "4. TOP 10 PLAYER OF THE MATCH WINNERS",
            f"{'Rank':<6} {'Player':<28} {'Awards':>8}",
            "-" * 44,
        ]
    )
    for entry in summary["top_players"]:
        lines.append(f"{entry['Rank']:<6} {entry['Player']:<28} {entry['Awards']:>8}")

    lines.extend(
        [
            "",
            "5. MATCHES PLAYED PER SEASON",
            f"{'Season':<10} {'Matches':>8}",
            "-" * 20,
        ]
    )
    for season_row in summary["matches_per_season"]:
        lines.append(f"{season_row['Season']:<10} {season_row['Matches']:>8}")

    target_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_csv_report(analyzer: IPLAnalyzer, target_path: Path) -> None:
    """Write structured analysis summary sections to a CSV file."""
    summary = analyzer.build_full_summary()
    overview = summary["overview"]
    toss = summary["toss_analysis"]

    with target_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(["Section", "Item", "Metric_1", "Metric_2", "Metric_3"])

        writer.writerow(["Dataset Overview", "Total rows", overview["total_rows"], "", ""])
        writer.writerow(["Dataset Overview", "Total columns", overview["total_columns"], "", ""])
        writer.writerow(["Dataset Overview", "Decided matches", overview["decided_matches"], "", ""])
        writer.writerow(["Dataset Overview", "No-result matches", overview["no_result_matches"], "", ""])
        writer.writerow(
            ["Dataset Overview", "Seasons covered", ", ".join(overview["seasons_covered"]), "", ""]
        )

        for row in summary["team_performance"]:
            writer.writerow(
                ["Team Performance", row["Team"], row["Played"], row["Won"], f"{row['Win%']:.2f}%"]
            )

        writer.writerow(
            ["Toss Analysis", "Matches with a winner", toss["matches_with_winner"], "", ""]
        )
        writer.writerow(
            ["Toss Analysis", "Toss winner won", toss["toss_winner_won"], "", ""]
        )
        writer.writerow(
            ["Toss Analysis", "Toss winner lost", toss["toss_winner_lost"], "", ""]
        )
        writer.writerow(
            ["Toss Analysis", "Toss winner win%", f"{toss['toss_winner_win_pct']:.2f}%", "", ""]
        )

        for entry in summary["top_players"]:
            writer.writerow(
                ["Top Player of the Match", entry["Player"], entry["Rank"], entry["Awards"], ""]
            )

        for season_row in summary["matches_per_season"]:
            writer.writerow(
                ["Matches Per Season", season_row["Season"], season_row["Matches"], "", ""]
            )


def save_report(analyzer: IPLAnalyzer) -> None:
    """Prompt for output filename and save the full IPL analysis report."""
    filename = input("Enter report filename (e.g., summary.txt or summary.csv): ").strip()
    if not filename:
        filename = "summary.txt"

    target_path = Path(filename)
    try:
        if target_path.parent != Path("."):
            target_path.parent.mkdir(parents=True, exist_ok=True)
        if target_path.suffix.lower() == ".csv":
            _write_csv_report(analyzer, target_path)
        else:
            _write_text_report(analyzer, target_path)
        print(f"Report saved to {filename}")
    except OSError as err:
        print(f"Failed to save report: {err}")


def main() -> None:
    """Run the interactive IPL Match Analyzer CLI application."""
    try:
        analyzer = IPLAnalyzer("matches.csv")
    except FileNotFoundError as err:
        print(f"Error: {err}")
        return

    actions = {
        1: display_dataset_overview,
        2: display_team_performance,
        3: display_toss_analysis,
        4: display_venue_analysis,
        5: display_top_players,
        6: display_head_to_head,
        7: display_charts,
        8: save_report,
    }

    while True:
        print_menu()
        try:
            raw_choice = input("Enter your choice (0-8): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for using IPL Match Analyzer.")
            break

        try:
            choice = int(raw_choice)
        except ValueError:
            print("Invalid input. Please enter a number from 0 to 8.")
            continue

        if choice == 0:
            print("Thank you for using IPL Match Analyzer.")
            break

        handler = actions.get(choice)
        if handler is None:
            print("Invalid input. Please enter a number from 0 to 8.")
            continue

        try:
            handler(analyzer)
        except (EOFError, KeyboardInterrupt):
            print("\nThank you for using IPL Match Analyzer.")
            break


if __name__ == "__main__":
    main()
