# CIS680 Phase 2 Plan: Retirement Calculator

## 1. Project & Developer Info
*   **Student Name**: [Your Name]
*   **Date**: 2026-02-13
*   **Project Name**: Retirement Calculator
*   **Codeword**: "Golden Nest"
*   **Language & Framework**: Python (Flask) + HTML/CSS/JavaScript (Chart.js for visualizations).
    *   *Reasoning*: Flask provides a lightweight backend for calculation logic and routing, while Chart.js is excellent for the required visualizations (nest egg growth). This stack aligns with previous coursework (Mortgage Calculator).

## 2. Software Development Approach
*   **Approach Name**: **"Agile Iteratio"**
*   **Description**: I will build the application in small, manageable milestones. I will start with a "Walking Skeleton" (basic input/output), then add layer upon layer of complexity (visualizations, scenario comparison, styling). This allows for early error detection and continuous refinement.

## 3. Success Strategies (Getting Unstuck)
1.  **"Rubber Ducking" & Flowcharting**: When logic gets complex (especially the year-over-year nest egg calculation with inflation and salary growth), I will map out the algorithm on paper or a whiteboard before coding.
2.  **Modular Debugging**: I will write small, isolated test scripts for the core calculation logic (e.g., a function that just calculates one year's growth) to verify correctness before integrating it into the full web app.
3.  **Documentation First**: Before implementing a feature, I will write a brief comment block explaining inputs and expected outputs. This clarifies my thought process and often reveals edge cases early.
4.  **Browser DevTools**: for UI/UX debugging, especially for Chart.js rendering issues and CSS layout problems.
5.  **Incremental Commits**: I will save my work frequently (as required) to ensure I have "snapshots" to revert to if a new feature breaks existing functionality.

## 4. Technical & Domain Expertise Inventory

| Area | Topic | Current Proficiency | Plan to Address Gaps |
| :--- | :--- | :--- | :--- |
| **Tech** | Python (Flask) Routes/Templates | Proficient | Review Phase 1 code for refresher. |
| **Tech** | JavaScript (Chart.js) | Intermediate | Create a small "Hello World" chart prototype early. |
| **Tech** | CSS/UI Design (Responsive) | Intermediate | Use a CSS framework (like Bootstrap or Tailwind) or simple CSS Grid. |
| **Domain** | Compound Interest Logic | Proficient | Double-check formulas against provided resources (Bankrate). |
| **Domain** | Inflation/Salary Growth Math | Intermediate | Verify math with manual Excel calculation examples. |
| **Domain** | Retirement "Safe Withdrawal" | Beginner | Read the provided articles (Bankrate, Financial Mentor). |

## 5. Rough Timeline & Milestones
*Note: This timeline is designed for a 2-3 week sprint.*

#### Week 1: Core Logic & Basic Interface
*   **Checkpoint 1.1 (Day 1-2): "The Engine"**
    *   Goal: Implement the core Python function `calculate_retirement(...)`.
    *   Deliverable: A Python script that takes hardcoded inputs and prints the year-by-year nest egg to the console.
    *   *Validation Check*: Compare output against a manual Excel sheet.
*   **Checkpoint 1.2 (Day 3-4): "The Skeleton"**
    *   Goal: Create the minimal Flask app.
    *   Deliverable: A web page with a form for all 10 required inputs and a "Calculate" button that displays raw results (text/table).

#### Week 2: Visualization & Scenarios
*   **Checkpoint 2.1 (Day 5-7): "The Picture"**
    *   Goal: Integrate Chart.js.
    *   Deliverable: A line chart showing Nest Egg growth over time (Age vs. $).
*   **Checkpoint 2.2 (Day 8-10): "Double Vision" (Scenario Comparison)**
    *   Goal: Implement the logic to handle two distinct scenarios.
    *   Deliverable: UI update to allow "Add Scenario" or separate side-by-side forms, and a chart that plots two lines for comparison.

#### Week 3: Polish & Verification
*   **Checkpoint 3.1 (Day 11-12): "The Polish"**
    *   Goal: UX improvements. Input validation (prevent negative numbers), better formatting (currency symbols), and responsive payout.
    *   Deliverable: A professional-looking dashboard.
*   **Checkpoint 3.2 (Day 13-14): "Final Countdown"**
    *   Goal: Final testing and documentation.
    *   Deliverable: "Lessons Learned" report, final code cleanup, and demo recording (if required).

## 6. Milestone Estimates

| Milestone | Estimated Time | Complexity (1-10) | Notes |
| :--- | :--- | :--- | :--- |
| **1.1 Core Logic Engine** | 3-4 Hours | 7 | The math needs to be perfect (inflation + compounding). |
| **1.2 Flask Skeleton** | 2 Hours | 3 | Standard boilerplate setup. |
| **2.1 Visualizations (Charts)** | 4 Hours | 6 | Passing data from Flask to JS correctly can be tricky. |
| **2.2 Scenario Comparison** | 5 Hours | 8 | Managing state for multiple scenarios requires careful design. |
| **3.1 UI/UX Polish** | 3 Hours | 4 | CSS tweaking can be time-consuming but straightforward. |
| **3.2 Documentation/Verify** | 3 Hours | 2 | Writing the report and recording the demo. |

## 7. Optional Features (Ideas)
*   **"Monte Carlo" Simulation**: randomize returns slightly to show a "range" of possible outcomes instead of a single line.
*   **PDF Export**: Allow the user to download their retirement plan as a PDF.
*   **Inflation Toggle**: Easy toggle to see results in "Today's Dollars" vs "Future Dollars".
