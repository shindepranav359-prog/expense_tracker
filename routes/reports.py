import csv
import io
from datetime import datetime, date, timedelta
from flask import Blueprint, render_template, request, Response, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Income, Expense

reports_bp = Blueprint('reports', __name__)

def get_report_data(user_id, start_date, end_date):
    """
    Helper function to aggregate financial data between two dates.
    This separates business logic from route representations, making it easy
    to add CSV, PDF, or other export formats later.
    """
    # 1. Fetch transactions within range
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        Expense.date >= start_date,
        Expense.date <= end_date
    ).order_by(Expense.date.desc()).all()

    incomes = Income.query.filter(
        Income.user_id == user_id,
        Income.date >= start_date,
        Income.date <= end_date
    ).order_by(Income.date.desc()).all()

    # 2. Key totals
    total_expense = sum(e.amount for e in expenses)
    total_income = sum(i.amount for i in incomes)
    savings = total_income - total_expense

    # 3. Highest items
    highest_expense = max(expenses, key=lambda e: e.amount, default=None)
    highest_income = max(incomes, key=lambda i: i.amount, default=None)

    # 4. Category breakdowns
    category_expenses = {}
    for e in expenses:
        category_expenses[e.category] = category_expenses.get(e.category, 0.0) + e.amount

    category_incomes = {}
    for i in incomes:
        category_incomes[i.category] = category_incomes.get(i.category, 0.0) + i.amount

    # 5. Average Monthly Expense in this range
    # Find number of unique months in this range
    months_in_range = set()
    curr = start_date
    while curr <= end_date:
        months_in_range.add((curr.year, curr.month))
        # Add roughly 28 days to jump ahead
        curr += timedelta(days=28)
    # Ensure end date month is in the set
    months_in_range.add((end_date.year, end_date.month))
    
    num_months = len(months_in_range)
    avg_monthly_expense = total_expense / num_months if num_months > 0 else 0.0

    return {
        'expenses': expenses,
        'incomes': incomes,
        'total_expense': total_expense,
        'total_income': total_income,
        'savings': savings,
        'highest_expense': highest_expense,
        'highest_income': highest_income,
        'category_expenses': category_expenses,
        'category_incomes': category_incomes,
        'avg_monthly_expense': avg_monthly_expense,
        'start_date': start_date,
        'end_date': end_date
    }


@reports_bp.route('/', methods=['GET'])
@login_required
def index():
    """Render the reports page with options to filter and view summaries."""
    preset = request.args.get('preset', 'this_month')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')

    today = date.today()

    # Determine date range based on presets
    if preset == 'this_month':
        start_date = date(today.year, today.month, 1)
        end_date = today
    elif preset == 'last_month':
        # Calculate last month's range
        first_day_this_month = date(today.year, today.month, 1)
        end_date = first_day_this_month - timedelta(days=1)
        start_date = date(end_date.year, end_date.month, 1)
    elif preset == 'this_year':
        start_date = date(today.year, 1, 1)
        end_date = today
    elif preset == 'custom' and start_date_str and end_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Invalid custom dates. Defaulting to this month.', 'danger')
            preset = 'this_month'
            start_date = date(today.year, today.month, 1)
            end_date = today
    else:
        # Fallback to this month
        preset = 'this_month'
        start_date = date(today.year, today.month, 1)
        end_date = today

    report_data = get_report_data(current_user.id, start_date, end_date)
    # Drop the raw date objects from report_data; the template needs the
    # formatted strings passed below instead (avoids duplicate keyword args).
    report_data.pop('start_date', None)
    report_data.pop('end_date', None)

    return render_template(
        'reports.html',
        preset=preset,
        start_date=start_date.strftime('%Y-%m-%d'),
        end_date=end_date.strftime('%Y-%m-%d'),
        **report_data
    )


@reports_bp.route('/export/csv', methods=['GET'])
@login_required
def export_csv():
    """Export the filtered report data as a CSV file."""
    preset = request.args.get('preset', 'this_month')
    start_date_str = request.args.get('start_date', '')
    end_date_str = request.args.get('end_date', '')

    today = date.today()

    # Determine range
    if preset == 'this_month':
        start_date = date(today.year, today.month, 1)
        end_date = today
    elif preset == 'last_month':
        first_day_this_month = date(today.year, today.month, 1)
        end_date = first_day_this_month - timedelta(days=1)
        start_date = date(end_date.year, end_date.month, 1)
    elif preset == 'this_year':
        start_date = date(today.year, 1, 1)
        end_date = today
    elif preset == 'custom' and start_date_str and end_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            start_date = date(today.year, today.month, 1)
            end_date = today
    else:
        start_date = date(today.year, today.month, 1)
        end_date = today

    report_data = get_report_data(current_user.id, start_date, end_date)

    # Generate CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # 1. Title & Meta
    writer.writerow(['EXPENSE TRACKER FINANCIAL REPORT'])
    writer.writerow(['User', current_user.username])
    writer.writerow(['Period', f"{start_date} to {end_date}"])
    writer.writerow([])

    # 2. KPI Summary
    currency = current_app.config.get('CURRENCY_SYMBOL', '')
    writer.writerow(['SUMMARY STATISTICS'])
    writer.writerow(['Total Income', f"{currency}{report_data['total_income']:.2f}"])
    writer.writerow(['Total Expense', f"{currency}{report_data['total_expense']:.2f}"])
    writer.writerow(['Net Savings', f"{currency}{report_data['savings']:.2f}"])
    writer.writerow(['Average Monthly Expense', f"{currency}{report_data['avg_monthly_expense']:.2f}"])
    writer.writerow([])

    # 3. Incomes table
    writer.writerow(['INCOME TRANSACTIONS'])
    writer.writerow(['Date', 'Category', 'Description', 'Amount'])
    for inc in report_data['incomes']:
        writer.writerow([inc.date, inc.category, inc.description or '', f"{inc.amount:.2f}"])
    writer.writerow([])

    # 4. Expenses table
    writer.writerow(['EXPENSE TRANSACTIONS'])
    writer.writerow(['Date', 'Category', 'Description', 'Amount'])
    for exp in report_data['expenses']:
        writer.writerow([exp.date, exp.category, exp.description or '', f"{exp.amount:.2f}"])

    # Prepare response
    csv_data = output.getvalue()
    filename = f"report_{start_date}_to_{end_date}.csv"

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename={filename}"}
    )


@reports_bp.route('/export/pdf', methods=['GET'])
@login_required
def export_pdf():
    """
    Placeholder endpoint for future PDF export functionality.
    To implement, you can use libraries like reportlab, xhtml2pdf, or weasyprint.
    """
    # For now, flash a message and redirect back
    flash('PDF export functionality is currently a placeholder and will be added in a future update.', 'info')
    return redirect(request.referrer or url_for('reports.index'))
