"""Data loading, cleaning, and statistical computation for IPL Match Analyzer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# Mapping of historical/variant franchise names to standardized team names
TEAM_NAME_MAP: dict[str, str] = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
}

# Mapping of variant stadium names to standardized venue names
VENUE_NAME_MAP: dict[str, str] = {
    "Arun Jaitley Stadium, Delhi": "Arun Jaitley Stadium",
    "Brabourne Stadium, Mumbai": "Brabourne Stadium",
    "Dr DY Patil Sports Academy, Mumbai": "Dr DY Patil Sports Academy",
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam": (
        "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium"
    ),
    "Eden Gardens, Kolkata": "Eden Gardens",
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": (
        "Himachal Pradesh Cricket Association Stadium"
    ),
    "M Chinnaswamy Stadium, Bengaluru": "M Chinnaswamy Stadium",
    "M.Chinnaswamy Stadium": "M Chinnaswamy Stadium",
    "MA Chidambaram Stadium, Chepauk": "MA Chidambaram Stadium",
    "MA Chidambaram Stadium, Chepauk, Chennai": "MA Chidambaram Stadium",
    "Maharashtra Cricket Association Stadium, Pune": (
        "Maharashtra Cricket Association Stadium"
    ),
    "Punjab Cricket Association IS Bindra Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Punjab Cricket Association Stadium, Mohali": (
        "Punjab Cricket Association IS Bindra Stadium"
    ),
    "Rajiv Gandhi International Stadium, Uppal": "Rajiv Gandhi International Stadium",
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": (
        "Rajiv Gandhi International Stadium"
    ),
    "Sawai Mansingh Stadium, Jaipur": "Sawai Mansingh Stadium",
    "Wankhede Stadium, Mumbai": "Wankhede Stadium",
}

# Mapping of multi-year/slash season labels to the actual IPL season year
SEASON_MAP: dict[str, str] = {
    "2007/08": "2008",
    "2009/10": "2010",
    "2020/21": "2020",
}

TEAM_COLUMNS: tuple[str, ...] = ("team1", "team2", "toss_winner", "winner")


class IPLAnalyzer:
    """Loads, cleans, standardizes, and analyzes IPL match data from CSV."""

    def __init__(self, csv_path: str | Path = "matches.csv") -> None:
        self.csv_path = Path(csv_path)
        self.raw_df: pd.DataFrame = self._load_data()
        self.raw_metadata: dict[str, Any] = self._inspect_raw_dataset()
        self.df: pd.DataFrame = self._clean_data(self.raw_df)
        self.decided_df: pd.DataFrame = self._filter_decided_matches(self.df)

    def _load_data(self) -> pd.DataFrame:
        """Load matches CSV and raise FileNotFoundError if missing."""
        if not self.csv_path.is_file():
            raise FileNotFoundError(
                f"Dataset file '{self.csv_path}' was not found."
            )
        return pd.read_csv(self.csv_path)

    def _inspect_raw_dataset(self) -> dict[str, Any]:
        """Capture exact raw schema, missing value counts, and seasons before cleaning."""
        missing_series = self.raw_df.isnull().sum()
        raw_seasons = sorted(self.raw_df["season"].astype(str).unique().tolist())
        return {
            "rows": int(self.raw_df.shape[0]),
            "columns": int(self.raw_df.shape[1]),
            "column_names": list(self.raw_df.columns),
            "dtypes": {col: str(dtype) for col, dtype in self.raw_df.dtypes.items()},
            "missing_values": {
                col: int(count) for col, count in missing_series.items()
            },
            "raw_seasons": raw_seasons,
        }

    @staticmethod
    def _normalize_season(value: Any) -> str:
        """Standardize season string (e.g., '2020/21' -> '2020')."""
        text = str(value).strip()
        if text in SEASON_MAP:
            return SEASON_MAP[text]
        if "/" in text:
            return text.split("/", 1)[0].strip()
        return text

    @staticmethod
    def _clean_data(raw_df: pd.DataFrame) -> pd.DataFrame:
        """Clean missing values and standardize teams, venues, and seasons."""
        df = raw_df.copy()

        # Strip surrounding whitespace on string columns while preserving NaNs
        object_cols = df.select_dtypes(include=["object", "string"]).columns
        for col in object_cols:
            mask = df[col].notna()
            df.loc[mask, col] = df.loc[mask, col].astype(str).str.strip()

        # Standardize team names across all team-identifying columns
        for col in TEAM_COLUMNS:
            if col in df.columns:
                df[col] = df[col].replace(TEAM_NAME_MAP)

        # Standardize venue names and seasons
        if "venue" in df.columns:
            df["venue"] = df["venue"].replace(VENUE_NAME_MAP)

        if "season" in df.columns:
            df["season"] = df["season"].apply(IPLAnalyzer._normalize_season)

        if "toss_decision" in df.columns:
            df["toss_decision"] = df["toss_decision"].str.lower()

        # Fill non-outcome missing metadata cleanly without inventing match winners
        fill_defaults: dict[str, Any] = {
            "city": "Unknown",
            "player_of_match": "None",
            "method": "Standard",
        }
        for col, default_val in fill_defaults.items():
            if col in df.columns:
                df[col] = df[col].fillna(default_val)

        for numeric_col in ("result_margin", "target_runs", "target_overs"):
            if numeric_col in df.columns:
                df[numeric_col] = pd.to_numeric(df[numeric_col], errors="coerce")

        # Identify which team batted first to support accurate venue win splits
        df["batting_first_team"] = np.where(
            df["toss_decision"] == "bat",
            df["toss_winner"],
            np.where(
                df["toss_winner"] == df["team1"],
                df["team2"],
                df["team1"],
            ),
        )

        return df

    @staticmethod
    def _filter_decided_matches(df: pd.DataFrame) -> pd.DataFrame:
        """Return only matches that have a valid winner (excludes no-result matches)."""
        has_winner = df["winner"].notna() & (df["winner"].astype(str).str.strip() != "")
        if "result" in df.columns:
            has_winner = has_winner & (df["result"].str.lower() != "no result")
        return df.loc[has_winner].copy()

    def get_available_teams(self) -> list[str]:
        """Return sorted list of standardized team names."""
        teams: set[str] = set()
        for col in ("team1", "team2", "winner"):
            if col in self.df.columns:
                teams.update(self.df[col].dropna().unique().tolist())
        return sorted(teams)

    def get_available_venues(self) -> list[str]:
        """Return sorted list of standardized venue names."""
        return sorted(self.df["venue"].dropna().unique().tolist())

    def resolve_team_name(self, query: str) -> str:
        """Resolve a user-supplied team name (exact, alias, or unique partial match)."""
        cleaned = query.strip()
        if not cleaned:
            raise ValueError("Team not found. Please try again.")

        # Check legacy alias mapping case-insensitively first
        alias_lookup = {k.lower(): v for k, v in TEAM_NAME_MAP.items()}
        if cleaned.lower() in alias_lookup:
            return alias_lookup[cleaned.lower()]

        teams = self.get_available_teams()
        exact_matches = [t for t in teams if t.lower() == cleaned.lower()]
        if exact_matches:
            return exact_matches[0]

        partial_matches = [t for t in teams if cleaned.lower() in t.lower()]
        if len(partial_matches) == 1:
            return partial_matches[0]

        raise ValueError("Team not found. Please try again.")

    def resolve_venue_name(self, query: str) -> str:
        """Resolve a user-supplied venue name (exact, alias, or partial match)."""
        cleaned = query.strip()
        if not cleaned:
            raise ValueError("Venue not found. Please try again.")

        alias_lookup = {k.lower(): v for k, v in VENUE_NAME_MAP.items()}
        if cleaned.lower() in alias_lookup:
            return alias_lookup[cleaned.lower()]

        venues = self.get_available_venues()
        exact_matches = [v for v in venues if v.lower() == cleaned.lower()]
        if exact_matches:
            return exact_matches[0]

        partial_matches = [v for v in venues if cleaned.lower() in v.lower()]
        if len(partial_matches) == 1:
            return partial_matches[0]
        if len(partial_matches) > 1:
            # Prefer shortest match when partial text uniquely identifies a prefix
            prefix_matches = [
                v for v in partial_matches if v.lower().startswith(cleaned.lower())
            ]
            if len(prefix_matches) == 1:
                return prefix_matches[0]
            raise ValueError(
                "Multiple venues match that input: "
                + ", ".join(partial_matches)
                + ". Venue not found. Please try again."
            )

        raise ValueError("Venue not found. Please try again.")

    def get_dataset_overview(self) -> dict[str, Any]:
        """Return dataset structure, missing value counts, and seasons covered."""
        seasons_covered = sorted(self.df["season"].unique().tolist())
        return {
            "total_rows": self.raw_metadata["rows"],
            "total_columns": self.raw_metadata["columns"],
            "column_names": self.raw_metadata["column_names"],
            "dtypes": self.raw_metadata["dtypes"],
            "missing_values": self.raw_metadata["missing_values"],
            "seasons_covered": seasons_covered,
            "raw_seasons": self.raw_metadata["raw_seasons"],
            "decided_matches": int(len(self.decided_df)),
            "no_result_matches": int(len(self.df) - len(self.decided_df)),
        }

    def get_team_performance(self) -> list[dict[str, Any]]:
        """Compute Played, Won, and Win% per team excluding no-result matches."""
        decided = self.decided_df
        wins_by_team = decided["winner"].value_counts()

        rows: list[dict[str, Any]] = []
        for team in self.get_available_teams():
            played = int(
                np.sum((decided["team1"] == team) | (decided["team2"] == team))
            )
            won = int(wins_by_team.get(team, 0))
            win_pct = round(float(np.divide(won, played) * 100), 2) if played > 0 else 0.0
            rows.append(
                {
                    "Team": team,
                    "Played": played,
                    "Won": won,
                    "Win%": win_pct,
                }
            )

        rows.sort(key=lambda item: (item["Won"], item["Win%"]), reverse=True)
        return rows

    def get_toss_analysis(self) -> dict[str, Any]:
        """Analyze whether winning the toss correlates with winning the match."""
        decided = self.decided_df
        total_with_winner = int(len(decided))
        toss_won_match = int(np.sum(decided["toss_winner"] == decided["winner"]))
        toss_lost_match = total_with_winner - toss_won_match
        win_pct = (
            round(float(np.divide(toss_won_match, total_with_winner) * 100), 2)
            if total_with_winner > 0
            else 0.0
        )
        return {
            "matches_with_winner": total_with_winner,
            "toss_winner_won": toss_won_match,
            "toss_winner_lost": toss_lost_match,
            "toss_winner_win_pct": win_pct,
        }

    def get_venue_analysis(self, venue_query: str) -> dict[str, Any]:
        """Compute batting-first vs fielding-first win statistics for a venue."""
        venue_name = self.resolve_venue_name(venue_query)
        venue_decided = self.decided_df[self.decided_df["venue"] == venue_name]
        matches_with_winner = int(len(venue_decided))

        won_batting_first = int(
            np.sum(venue_decided["winner"] == venue_decided["batting_first_team"])
        )
        won_fielding_first = matches_with_winner - won_batting_first

        bat_first_pct = (
            round(float(np.divide(won_batting_first, matches_with_winner) * 100), 2)
            if matches_with_winner > 0
            else 0.0
        )
        field_first_pct = (
            round(float(np.divide(won_fielding_first, matches_with_winner) * 100), 2)
            if matches_with_winner > 0
            else 0.0
        )

        return {
            "venue": venue_name,
            "matches_with_winner": matches_with_winner,
            "won_batting_first": won_batting_first,
            "won_batting_first_pct": bat_first_pct,
            "won_fielding_first": won_fielding_first,
            "won_fielding_first_pct": field_first_pct,
        }

    def get_top_players_of_match(self, top_n: int = 10) -> list[dict[str, Any]]:
        """Return top N players with the most Player of the Match awards."""
        valid_players = self.df[
            self.df["player_of_match"].notna()
            & (self.df["player_of_match"] != "None")
        ]["player_of_match"]
        counts = valid_players.value_counts().head(top_n)
        return [
            {"Rank": idx, "Player": player, "Awards": int(awards)}
            for idx, (player, awards) in enumerate(counts.items(), start=1)
        ]

    def get_head_to_head(self, team1_query: str, team2_query: str) -> dict[str, Any]:
        """Return head-to-head match counts between two standardized teams."""
        team1 = self.resolve_team_name(team1_query)
        team2 = self.resolve_team_name(team2_query)

        if team1 == team2:
            raise ValueError("Please choose two different teams for head-to-head comparison.")

        mask = ((self.df["team1"] == team1) & (self.df["team2"] == team2)) | (
            (self.df["team1"] == team2) & (self.df["team2"] == team1)
        )
        h2h_df = self.df[mask]
        matches_played = int(len(h2h_df))
        team1_won = int(np.sum(h2h_df["winner"] == team1))
        team2_won = int(np.sum(h2h_df["winner"] == team2))
        no_result = matches_played - team1_won - team2_won

        return {
            "team1": team1,
            "team2": team2,
            "matches_played": matches_played,
            "team1_won": team1_won,
            "team2_won": team2_won,
            "no_result": no_result,
        }

    def get_matches_per_season(self) -> list[dict[str, Any]]:
        """Return match counts per standardized season sorted chronologically."""
        season_counts = self.df["season"].value_counts()
        sorted_seasons = sorted(season_counts.index.tolist(), key=lambda s: int(s))
        return [
            {"Season": season, "Matches": int(season_counts[season])}
            for season in sorted_seasons
        ]

    def build_full_summary(self) -> dict[str, Any]:
        """Build a complete dictionary of all analysis results for reporting."""
        return {
            "overview": self.get_dataset_overview(),
            "team_performance": self.get_team_performance(),
            "toss_analysis": self.get_toss_analysis(),
            "top_players": self.get_top_players_of_match(top_n=10),
            "matches_per_season": self.get_matches_per_season(),
        }
