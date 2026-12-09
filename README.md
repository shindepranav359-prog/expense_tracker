# SmartTrack - Personal Expense & Budget Tracker

SmartTrack is a secure, modern, full-stack personal finance and expense tracking web application built using Python, Flask, and SQLite. It provides users with dynamic visual analytics on incomes, expenses, and monthly budget limits.

---

## Key Features

- **Robust Authentication**: Secure registration, login, logout, and session management using Flask-Login. Uses Werkzeug password hashing (no plain text passwords stored). Supports "Remember Me" cookies.
- **Transaction Logs (CRUD)**: Create, Read, Update, and Delete actions for both Income and Expenses with server-side validation.
- **Search & Filtering**: Quick database search by description or exact amount, filterable by categories and date ranges.
- **Interactive Dashboard**:
  - **Dynamic KPIs**: Total Income, Total Expenses, Current Balance, Monthly Spending, and Monthly Income cards.
  - **Charts (Chart.js)**: Expenses by Category (Pie Chart), Budget Usage (Doughnut Chart), and Income vs Expense Trends (Bar & Line Combo). Charts match Light and Dark themes dynamically.
- **Budget Module**: Set monthly spending limits. Displays progress bars and triggers warning alerts at 80% reached, 90% reached, and 100%+ exceeded thresholds.
- **Analytics & Exporting**: Generate reports for specific presets (This Month, Last Month, This Year) or custom date ranges. Export compiled statistics and transactions as CSV.
- **Profile Management**: Update account details (username, email) and reset passwords securely.
- **Premium UI/UX**:
  - Clean Bootstrap 5 responsiveness.
  - Glassmorphic navigation sidebar on desktop, offcanvas sidebar on mobile.
  - Smooth micro-animations.
  - Loading spinner overlay for blocking states.
  - Dark mode toggle with local storage memory persistence.

---

## Project Structure

```text
expense_tracker/
│── app.py                 # Application factory (create_app)
│── config.py              # Configuration settings (Database URI, secret keys)
│── models.py              # SQLAlchemy database models (User, Income, Expense, Budget)
│── forms.py               # Flask-WTF validator forms
│── requirements.txt       # Project dependencies
│── README.md              # Project documentation
│── .gitignore             # Git files to exclude
│── instance/              # Created automatically (contains expense_tracker.db)
│── static/
│   ├── css/
│   │   └── style.css      # Design system variables, dark mode styling, and animations
│   ├── js/
│   │   └── app.js         # Theme settings, UI states, and Chart.js initialization
│   └── images/
│── templates/
│   ├── base.html          # Main wrapper layout
│   ├── index.html         # Public landing page
│   ├── login.html         # Login page
│   ├── register.html      # Registration page
│   ├── dashboard.html     # Analytics and KPIs view
│   ├── expenses.html      # Expense management table and inline forms
│   ├── expenses_edit.html # Dedicated edit expense view
│   ├── income.html        # Income management table and inline forms
│   ├── income_edit.html   # Dedicated edit income view
│   ├── reports.html       # Financial summaries and export controls
│   ├── profile.html       # User account details & change password forms
│   └── settings.html      # Display preferences and data clear actions
└── routes/
    ├── auth.py            # Authentication, profile, settings blueprints
    ├── dashboard.py       # KPIs calculations and Chart.js endpoints
    ├── expense.py         # Expense CRUD endpoints
    ├── income.py          # Income CRUD endpoints
    ├── reports.py         # Summary analytics and CSV compiler
    └── budget.py          # Budget configuration and monitoring endpoints
```

---

## Installation & Setup

Follow these steps to run the project locally.

### Prerequisites
- Python 3.12 or higher installed.
- Git (optional, for cloning).

### 1. Clone or Copy the Files
Extract the project folder or clone it:
```bash
cd expense_tracker
```

### 2. Create a Virtual Environment
Initialize a Python virtual environment to manage dependencies:

**On Windows (Command Prompt / PowerShell):**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries using pip:
```bash
pip install -r requirements.txt
```

### 4. Run the Application
Start the Flask development server:
```bash
python app.py
```
Or use the Flask CLI:
```bash
flask run --debug
```

### 5. Access the Web App
Open your web browser and navigate to:
```text
http://127.0.5.1:5000/
```
The database SQLite tables (`instance/expense_tracker.db`) are created automatically inside `app.py` when the server starts for the first time.

---

## Future Enhancements

1. **PDF Exporting**: Incorporate PDF generation (e.g., using `reportlab` or `xhtml2pdf`) inside `routes/reports.py` (which already has a dedicated placeholder route `/reports/export/pdf`).
2. **Recurring Transactions**: Automatically log monthly bills, rent, or salary entries.
3. **Receipt Parsing**: Add receipt image uploads and use OCR to parse transaction amounts.
4. **Database Migrations**: Add `Flask-Migrate` to manage database changes in production.

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.


