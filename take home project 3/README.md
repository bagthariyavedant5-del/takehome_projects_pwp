# Save the Penny (Personal Expense Tracker)

A gamified, menu-driven Python CLI personal expense tracker (**Save the Piggy**) that tracks monthly spending against a target budget, persists expenses to CSV with `pandas`, motivates saving through Piggy's mood and achievement badges, and visualizes category spending with `matplotlib`.

---

## Project Structure

```text
take home project 3/
├── piggy_utils.py         # Mood logic, badge rules, and matplotlib pie chart generator
├── tracker.py             # ExpenseTracker class, category tuple, CSV load/save with pandas
├── main.py                # Interactive CLI menu loop (while + if-elif-else)
├── requirements.txt       # Python dependencies (pandas, matplotlib)
├── expenses.csv           # Sample monthly expense records (10 entries across 5 categories)
├── spending_pie_chart.png # Generated spending-by-category pie chart
└── README.md              # Setup, game rules, and screenshot placeholders
```

---

## Setup & How to Run

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the CLI application**:
   ```bash
   python main.py
   ```
3. **Startup workflow**:
   - Loads existing expenses from `expenses.csv` if present (or starts cleanly with an empty list if missing or empty).
   - Prompts `Enter monthly budget:` (must be a numeric value strictly greater than `0`).
   - Displays the interactive menu (`0`–`6`):
     ```text
     ===== SAVE THE PIGGY =====
     1. Add expense
     2. Show expenses
     3. Summary
     4. Piggy's mood
     5. My badges
     6. Pie chart
     0. Save and exit
     ```

---

## Game Rules

### Valid Expense Categories
Expenses must belong to one of the five categories defined as a Python tuple in `tracker.py`:
`("Food", "Travel", "Study", "Fun", "Other")` *(validated case-insensitively)*.

### Piggy's Mood
Calculated from `budget_used = (total_spent / budget) * 100`:

| Budget Used | Mood | Message |
| :--- | :--- | :--- |
| Below `50%` | `Happy` | `Great going!` |
| `50%` to below `80%` | `Okay` | `Keep an eye on it.` |
| `80%` to `100%` | `Worried` | `Slow down!` |
| Above `100%` | `Broke` | `Piggy is empty!` |

Example output: `Piggy is Okay: Keep an eye on it.`

### Achievement Badges
- **First Step**: Add at least `1` expense.
- **Record Keeper**: Add `10` or more expenses.
- **Smart Saver**: Have `10` or more expenses **and** use less than `80%` of the monthly budget.

Example output: `Badges: First Step, Record Keeper, Smart Saver` (or `Badges: None yet.` when no badges are earned).

---

## Sample Output & Visualization

With the sample `expenses.csv` (10 expenses totaling `3300.00` against a `5000.00` monthly budget):
- **Summary**: `Total spent : 3300.00`, `Money left : 1700.00`, `Budget used : 66.00%`
- **Mood**: `Piggy is Okay: Keep an eye on it.`
- **Badges**: `Badges: First Step, Record Keeper, Smart Saver`

![Spending by Category](spending_pie_chart.png)

---

## Screenshots

> Replace the placeholder image links below with your captured screenshots before pushing to GitHub.

### 1. Startup, Menu & Input Validation
`![Menu and Validation](screenshots/menu_and_validation.png)`

### 2. Expenses Table, Summary, Mood & Badges
`![Summary Mood and Badges](screenshots/summary_mood_badges.png)`

### 3. Spending by Category Pie Chart
`![Pie Chart Output](spending_pie_chart.png)`
