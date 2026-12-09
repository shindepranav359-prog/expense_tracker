from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models import db, Income
from forms import IncomeForm

income_bp = Blueprint('income', __name__)

@income_bp.route('/', methods=['GET'])
@login_required
def index():
    """List incomes with pagination, search, and filtering."""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    category = request.args.get('category', '').strip()
    start_date_str = request.args.get('start_date', '').strip()
    end_date_str = request.args.get('end_date', '').strip()

    # Start base query
    query = Income.query.filter_by(user_id=current_user.id)

    # 1. Search Query
    if search:
        is_numeric = False
        try:
            search_num = float(search)
            is_numeric = True
        except ValueError:
            pass

        if is_numeric:
            query = query.filter(
                (Income.description.ilike(f'%{search}%')) |
                (Income.category.ilike(f'%{search}%')) |
                (Income.amount == search_num)
            )
        else:
            query = query.filter(
                (Income.description.ilike(f'%{search}%')) |
                (Income.category.ilike(f'%{search}%'))
            )

    # 2. Category Filter
    if category and category != 'All':
        query = query.filter(Income.category == category)

    # 3. Date Range Filter
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            query = query.filter(Income.date >= start_date)
        except ValueError:
            flash('Invalid start date format.', 'danger')
            
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            query = query.filter(Income.date <= end_date)
        except ValueError:
            flash('Invalid end date format.', 'danger')

    # Order by date descending, then id descending
    query = query.order_by(Income.date.desc(), Income.id.desc())

    # Paginate
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    incomes = pagination.items

    # List of unique categories for the filter dropdown
    categories = ['Salary', 'Business', 'Freelancing', 'Investment', 'Gift', 'Other']

    # Form to add income
    form = IncomeForm()

    return render_template(
        'income.html',
        incomes=incomes,
        pagination=pagination,
        categories=categories,
        search=search,
        selected_category=category,
        start_date=start_date_str,
        end_date=end_date_str,
        form=form
    )


@income_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    """Add a new income."""
    form = IncomeForm()
    if form.validate_on_submit():
        income = Income(
            user_id=current_user.id,
            amount=form.amount.data,
            category=form.category.data,
            description=form.description.data.strip() if form.description.data else '',
            date=form.date.data
        )
        db.session.add(income)
        db.session.commit()
        flash('Income added successfully!', 'success')
        return redirect(url_for('income.index'))
    
    return render_template('income.html', form=form, incomes=[], pagination=None)


@income_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Edit an existing income entry."""
    income = Income.query.get_or_404(id)
    
    # Ownership verification
    if income.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('income.index'))

    form = IncomeForm(obj=income)
    if form.validate_on_submit():
        income.amount = form.amount.data
        income.category = form.category.data
        income.description = form.description.data.strip() if form.description.data else ''
        income.date = form.date.data
        db.session.commit()
        flash('Income updated successfully!', 'success')
        return redirect(url_for('income.index'))

    return render_template('income_edit.html', form=form, income=income)


@income_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    """Delete an income entry."""
    income = Income.query.get_or_404(id)
    
    # Ownership verification
    if income.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('income.index'))

    db.session.delete(income)
    db.session.commit()
    flash('Income deleted successfully!', 'success')
    return redirect(url_for('income.index'))
