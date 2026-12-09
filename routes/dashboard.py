from datetime import date, datetime, timedelta
from flask import Blueprint, render_template, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Income, Expense, Budget

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard page."""
    today = date.today()
    current_month = today.month
    current_year = today.year

    # 1. Total (All-time) Calculations
    total_income = db.session.query(func.sum(Income.amount)).filter(Income.user_id == current_user.id).scalar() or 0.0
    total_expense = db.session.query(func.sum(Expense.amount)).filter(Expense.user_id == current_user.id).scalar() or 0.0
    current_balance = total_income - total_expense

    # 2. Monthly Calculations (Current Month)
    monthly_income = db.session.query(func.sum(Income.amount)).filter(
        Income.user_id == current_user.id,
        func.extract('month', Income.date) == current_month,
        func.extract('year', Income.date) == current_year
    ).scalar() or 0.0

    monthly_expense = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == current_user.id,
        func.extract('month', Expense.date) == current_month,
        func.extract('year', Expense.date) == current_year
    ).scalar() or 0.0

    # 3. Budget Calculations
    budget_record = Budget.query.filter_by(
        user_id=current_user.id,
        month=current_month,
        year=current_year
    ).first()
    
    budget_amount = budget_record.budget_amount if budget_record else 0.0
    
    # Calculate progress and warnings
    budget_progress = 0.0
    budget_remaining = 0.0
    budget_warning_level = None  # 'warning' (80%), 'danger' (90%), 'exceeded' (100%+)
    
    if budget_amount > 0:
        budget_progress = (monthly_expense / budget_amount) * 100
        budget_remaining = budget_amount - monthly_expense
        if budget_progress >= 100:
            budget_warning_level = 'exceeded'
        elif budget_progress >= 90:
            budget_warning_level = 'danger'
        elif budget_progress >= 80:
            budget_warning_level = 'warning'

    # 4. Recent Transactions (Merge Income and Expense)
    # Get last 5 incomes
    recent_incomes = Income.query.filter_by(user_id=current_user.id).order_by(Income.date.desc(), Income.id.desc()).limit(5).all()
    # Get last 5 expenses
    recent_expenses = Expense.query.filter_by(user_id=current_user.id).order_by(Expense.date.desc(), Expense.id.desc()).limit(5).all()

    # Tag and combine
    transactions = []
    for inc in recent_incomes:
        transactions.append({
            'id': inc.id,
            'type': 'income',
            'amount': inc.amount,
            'category': inc.category,
            'description': inc.description,
            'date': inc.date
        })
    for exp in recent_expenses:
        transactions.append({
            'id': exp.id,
            'type': 'expense',
            'amount': exp.amount,
            'category': exp.category,
            'description': exp.description,
            'date': exp.date
        })

    # Sort combined list by date descending, then ID descending
    transactions = sorted(transactions, key=lambda x: (x['date'], x['id']), reverse=True)[:5]

    return render_template(
        'dashboard.html',
        total_income=total_income,
        total_expense=total_expense,
        current_balance=current_balance,
        monthly_income=monthly_income,
        monthly_expense=monthly_expense,
        budget_amount=budget_amount,
        budget_progress=budget_progress,
        budget_remaining=budget_remaining,
        budget_warning_level=budget_warning_level,
        recent_transactions=transactions
    )


@dashboard_bp.route('/data')
@login_required
def get_chart_data():
    """Fetch aggregated chart data for Chart.js in frontend."""
    today = date.today()
    current_month = today.month
    current_year = today.year

    # 1. Pie Chart: Expenses by Category (Current Month)
    expense_categories = db.session.query(
        Expense.category, func.sum(Expense.amount)
    ).filter(
        Expense.user_id == current_user.id,
        func.extract('month', Expense.date) == current_month,
        func.extract('year', Expense.date) == current_year
    ).group_by(Expense.category).all()

    expense_by_cat = {cat: float(amt) for cat, amt in expense_categories}

    # 2. Doughnut Chart: Budget Usage (Current Month)
    budget_record = Budget.query.filter_by(
        user_id=current_user.id, month=current_month, year=current_year
    ).first()
    
    budget_amount = budget_record.budget_amount if budget_record else 0.0
    monthly_expense = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == current_user.id,
        func.extract('month', Expense.date) == current_month,
        func.extract('year', Expense.date) == current_year
    ).scalar() or 0.0

    budget_usage = {
        'budget': float(budget_amount),
        'spent': float(monthly_expense),
        'remaining': max(0.0, float(budget_amount - monthly_expense))
    }

    # 3. Bar & Line Chart: Last 6 Months Income vs Expense
    # Determine the start date (6 months ago)
    # Let's get the list of the last 6 months (including current month)
    months_list = []
    for i in range(5, -1, -1):
        # subtract months using year/month arithmetic
        m = current_month - i
        y = current_year
        if m <= 0:
            m += 12
            y -= 1
        months_list.append((y, m))

    monthly_summary = []
    for y, m in months_list:
        inc_sum = db.session.query(func.sum(Income.amount)).filter(
            Income.user_id == current_user.id,
            func.extract('month', Income.date) == m,
            func.extract('year', Income.date) == y
        ).scalar() or 0.0
        
        exp_sum = db.session.query(func.sum(Expense.amount)).filter(
            Expense.user_id == current_user.id,
            func.extract('month', Expense.date) == m,
            func.extract('year', Expense.date) == y
        ).scalar() or 0.0
        
        month_name = datetime(y, m, 1).strftime('%b %Y')
        monthly_summary.append({
            'month': month_name,
            'income': float(inc_sum),
            'expense': float(exp_sum)
        })

    return jsonify({
        'expense_by_category': expense_by_cat,
        'budget_usage': budget_usage,
        'monthly_history': monthly_summary
    })
