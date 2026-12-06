# IPL Match Analyzer

A modular, menu-driven Python command-line application for exploring and analyzing Indian Premier League (IPL) match data (`matches.csv`) using `pandas`, `numpy`, and `matplotlib`.

## Project Overview

IPL Match Analyzer loads historical IPL match records, cleans missing values, standardizes franchise names, stadium names, and season labels, and provides an interactive terminal menu to inspect team performance, toss impact, venue trends, top Player of the Match winners, head-to-head records, visualizations, and exportable reports.

### Project Structure

```text
.
├── analyzer.py        # IPLAnalyzer class for loading, cleaning, and statistical analysis
├── charts.py          # Matplotlib chart generation and PNG export utilities
├── main.py            # Interactive CLI menu loop and input/report handlers
├── matches.csv        # IPL match dataset (input)
├── requirements.txt   # Python package dependencies
├── summary.txt        # Sample generated summary report
├── charts/            # Output directory for generated PNG charts
│   ├── team_wins_bar.png
│   ├── toss_outcome_pie.png
│   └── matches_per_season_line.png
└── README.md
```

## How to Run

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Ensure `matches.csv` is in the project root directory**.
3. **Launch the CLI application**:
   ```bash
   python main.py
   ```
4. **Navigate the menu** by entering a number from `0` to `8`:
   - `1` — Dataset overview
   - `2` — Team performance
   - `3` — Toss analysis
   - `4` — Venue analysis (supports case-insensitive full or partial venue names)
   - `5` — Top Player of the Match winners (Top 10)
   - `6` — Head-to-head record between two teams
   - `7` — Show charts (generates & saves all 3 PNG charts into `charts/` and displays them)
   - `8` — Save report (writes a full summary to `.txt` or `.csv`)
   - `0` — Exit

## Dataset Details

- **Source file**: `matches.csv`
- **Total records**: 1,095 matches (1,090 decided matches with a winner; 5 `no result` matches excluded from win-percentage calculations)
- **Total columns**: 20
- **Exact column names**:
  `id`, `season`, `city`, `date`, `match_type`, `player_of_match`, `venue`, `team1`, `team2`, `toss_winner`, `toss_decision`, `winner`, `result`, `result_margin`, `target_runs`, `target_overs`, `super_over`, `method`, `umpire1`, `umpire2`
- **Seasons covered (17 seasons, 2008–2024)**:
  `2008`, `2009`, `2010`, `2011`, `2012`, `2013`, `2014`, `2015`, `2016`, `2017`, `2018`, `2019`, `2020`, `2021`, `2022`, `2023`, `2024`
  *(Raw multi-year season strings `'2007/08'`, `'2009/10'`, and `'2020/21'` are standardized to `'2008'`, `'2010'`, and `'2020'` respectively based on match dates.)*

### Data Cleaning & Standardization

- **Team standardization**:
  - `Delhi Daredevils` -> `Delhi Capitals`
  - `Kings XI Punjab` -> `Punjab Kings`
  - `Rising Pune Supergiants` -> `Rising Pune Supergiant`
  - `Royal Challengers Bangalore` -> `Royal Challengers Bengaluru`
- **Venue standardization**: Consolidates city-suffixed and punctuation variants (e.g., `Wankhede Stadium, Mumbai` -> `Wankhede Stadium`, `M.Chinnaswamy Stadium` / `M Chinnaswamy Stadium, Bengaluru` -> `M Chinnaswamy Stadium`, `MA Chidambaram Stadium, Chepauk, Chennai` -> `MA Chidambaram Stadium`).
- **Missing values**: Non-outcome metadata (`city`: 51 missing, `player_of_match`: 5 missing, `method`: 1,074 missing) are filled cleanly (`Unknown`, `None`, `Standard`), while the 5 matches with missing `winner` (`result == 'no result'`) are excluded from all win percentage calculations.

## Visual Analysis & Conclusions

### 1. Wins by Each Team

![IPL Wins by Each Team](charts/team_wins_bar.png)

**What the chart shows**: Total matches won by each standardized IPL franchise across all 1,090 decided matches from 2008 to 2024.

**Conclusion**: **Mumbai Indians** lead the league in total victories with **144 wins** (55.17% win rate across 261 decided matches), closely followed by **Chennai Super Kings** with **138 wins** (58.23% across 237 decided matches) and **Kolkata Knight Riders** with **131 wins** (52.19% across 251 decided matches). Among newer franchises with fewer seasons played, **Gujarat Titans** hold the highest overall win percentage at **62.22%** (28 wins in 45 decided matches), followed by **Lucknow Super Giants** at **55.81%** (24 wins in 43 decided matches).

### 2. Toss Winner Match Outcome

![Match Outcome for Toss Winners](charts/toss_outcome_pie.png)

**What the chart shows**: The proportion of decided matches (1,090 total) in which the team that won the coin toss went on to win versus lose the match.

**Conclusion — Does winning the toss help win the match?**
Across 1,090 decided IPL matches, the toss-winning team won **554 times (50.83%)** and lost **536 times (49.17%)**. Because 50.83% is barely above a 50/50 baseline (+0.83 percentage points), **winning the toss provides virtually no meaningful overall advantage in winning an IPL match**. Match outcomes are overwhelmingly decided by on-field execution and venue-specific conditions rather than the toss alone.

### 3. Matches Played in Each Season

![IPL Matches Played in Each Season](charts/matches_per_season_line.png)

**What the chart shows**: The total number of IPL matches played per standardized season from 2008 through 2024.

**Conclusion**: Most 8-team seasons featured **57 to 60 matches** (2008–2010 and 2014–2021). Match volume jumped during earlier tournament expansions in **2011–2013** (peaking at **76 matches in 2013** with 9–10 teams) and rose again starting in **2022** after the permanent expansion to 10 franchises (**74 matches** in 2022 and 2023, and **71 matches** in 2024).
