from datetime import date
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy import func
from models import db, Budget, Expense
from forms import BudgetForm

budget_bp = Blueprint('budget', __name__)

@budget_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    """Display budget status and handle budget creation/update."""
    today = date.today()
    selected_month = request.args.get('month', today.month, type=int)
    selected_year = request.args.get('year', today.year, type=int)

    # 1. Budget Form handling
    form = BudgetForm()
    
    # Pre-populate fields on GET request or if form not submitted
    if request.method == 'GET':
        form.month.data = str(selected_month)
        form.year.data = str(selected_year)
        # Check if record exists to pre-populate budget amount
        existing = Budget.query.filter_by(
            user_id=current_user.id, month=selected_month, year=selected_year
        ).first()
        if existing:
            form.budget_amount.data = existing.budget_amount

    # POST Form Submission
    if form.validate_on_submit():
        month = int(form.month.data)
        year = int(form.year.data)
        amount = form.budget_amount.data

        # Check if budget already exists for this month/year
        budget = Budget.query.filter_by(
            user_id=current_user.id, month=month, year=year
        ).first()

        if budget:
            budget.budget_amount = amount
            flash(f'Budget for {form.month.choices[month-1][1]} {year} has been updated!', 'success')
        else:
            budget = Budget(
                user_id=current_user.id,
                month=month,
                year=year,
                budget_amount=amount
            )
            db.session.add(budget)
            flash(f'Budget for {form.month.choices[month-1][1]} {year} set successfully!', 'success')
        
        db.session.commit()
        return redirect(url_for('budget.index', month=month, year=year))

    # 2. Retrieve selected budget status
    budget_record = Budget.query.filter_by(
        user_id=current_user.id,
        month=selected_month,
        year=selected_year
    ).first()

    budget_amount = budget_record.budget_amount if budget_record else 0.0

    # 3. Sum expenses for selected month & year
    spent = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == current_user.id,
        func.extract('month', Expense.date) == selected_month,
        func.extract('year', Expense.date) == selected_year
    ).scalar() or 0.0

    remaining = budget_amount - spent
    progress = 0.0
    if budget_amount > 0:
        progress = (spent / budget_amount) * 100

    # 4. Fetch all user budgets to list in a summary table
    user_budgets = Budget.query.filter_by(user_id=current_user.id).order_by(Budget.year.desc(), Budget.month.desc()).all()
    
    # Add month names for display
    month_names = {
        1: 'January', 2: 'February', 3: 'March', 4: 'April',
        5: 'May', 6: 'June', 7: 'July', 8: 'August',
        9: 'September', 10: 'October', 11: 'November', 12: 'December'
    }

    return render_template(
        'budget.html',
        form=form,
        budget_amount=budget_amount,
        spent=spent,
        remaining=remaining,
        progress=progress,
        selected_month=selected_month,
        selected_year=selected_year,
        month_names=month_names,
        user_budgets=user_budgets
    )


@budget_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    """Delete a budget configuration."""
    budget = Budget.query.get_or_404(id)
    
    # Ownership check
    if budget.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('budget.index'))

    db.session.delete(budget)
    db.session.commit()
    flash('Budget deleted successfully!', 'success')
    return redirect(url_for('budget.index'))
