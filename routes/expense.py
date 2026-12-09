from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models import db, Expense
from forms import ExpenseForm

expense_bp = Blueprint('expense', __name__)

@expense_bp.route('/', methods=['GET'])
@login_required
def index():
    """List expenses with pagination, search, and filtering."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    start_date_str = request.args.get('start_date', '').strip()
    end_date_str = request.args.get('end_date', '').strip()

    # Start base query
    query = Expense.query.filter_by(user_id=current_user.id)

    # 1. Search Query (description, category, amount, or date)
    if search:
        # Check if search is numeric to search by amount
        is_numeric = False
        try:
            search_num = float(search)
            is_numeric = True
        except ValueError:
            pass

        if is_numeric:
            query = query.filter(
                (Expense.description.ilike(f'%{search}%')) |
                (Expense.category.ilike(f'%{search}%')) |
                (Expense.amount == search_num)
            )
        else:
            query = query.filter(
                (Expense.description.ilike(f'%{search}%')) |
                (Expense.category.ilike(f'%{search}%'))
            )

    # 2. Category Filter
    if category and category != 'All':
        query = query.filter(Expense.category == category)

    # 3. Date Range Filter
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Expense.date >= start_date)
        except ValueError:
            flash('Invalid start date format.', 'danger')
            
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            query = query.filter(Expense.date <= end_date)
        except ValueError:
            flash('Invalid end date format.', 'danger')

    # Order by date descending, then id descending
    query = query.order_by(Expense.date.desc(), Expense.id.desc())

    # Paginate
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    expenses = pagination.items

    # List of unique categories for the filter dropdown
    categories = ['Food', 'Shopping', 'Travel', 'Bills', 'Rent', 'Entertainment', 'Healthcare', 'Education', 'Other']

    # Form to add expense inline or via modal
    form = ExpenseForm()

    return render_template(
        'expenses.html',
        expenses=expenses,
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category,
        start_date=start_date_str,
        end_date=end_date_str,
        form=form
    )


@expense_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    """Add a new expense."""
    form = ExpenseForm()
    if form.validate_on_submit():
        expense = Expense(
            user_id=current_user.id,
            amount=form.amount.data,
            category=form.category.data,
            description=form.description.data.strip() if form.description.data else '',
            date=form.date.data
        )
        db.session.add(expense)
        db.session.commit()
        flash('Expense added successfully!', 'success')
        return redirect(url_for('expense.index'))
    
    return render_template('expenses.html', form=form, expenses=[], pagination=None)


@expense_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit an existing expense."""
    expense = Expense.query.get_or_404(id)
    
    # Ownership verification
    if expense.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('expense.index'))

    form = ExpenseForm(obj=expense)
    if form.validate_on_submit():
        expense.amount = form.amount.data
        expense.category = form.category.data
        expense.description = form.description.data.strip() if form.description.data else ''
        expense.date = form.date.data
        db.session.commit()
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('expense.index'))

    return render_template('expenses_edit.html', form=form, expense=expense)


@expense_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    """Delete an expense."""
    expense = Expense.query.get_or_404(id)
    
    # Ownership verification
    if expense.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('expense.index'))

    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('expense.index'))
