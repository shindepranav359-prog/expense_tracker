from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from forms import RegisterForm, LoginForm, ProfileForm, ChangePasswordForm

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    """Public landing page."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    return render_template('index.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Register a new user."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower()
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register.html', form=form)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Log in an existing user."""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
        
    form = LoginForm()
    if form.validate_on_submit():
        input_val = form.username_or_email.data.strip()
        user = User.query.filter((User.username == input_val) | (User.email == input_val.lower())).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Invalid username/email or password.', 'danger')
            
    return render_template('login.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """Log out current user."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.index'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """Update profile and display profile details."""
    profile_form = ProfileForm(
        original_username=current_user.username,
        original_email=current_user.email
    )
    password_form = ChangePasswordForm()
    
    # Check which form was submitted
    form_type = request.form.get('form_type')
    
    if form_type == 'profile' and profile_form.validate_on_submit():
        current_user.username = profile_form.username.data.strip()
        current_user.email = profile_form.email.data.strip().lower()
        db.session.commit()
        flash('Your profile details have been updated.', 'success')
        return redirect(url_for('auth.profile'))
        
    elif form_type == 'password' and password_form.validate_on_submit():
        if current_user.check_password(password_form.old_password.data):
            current_user.set_password(password_form.new_password.data)
            db.session.commit()
            flash('Your password has been changed successfully.', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Incorrect current password.', 'danger')
            
    # Pre-populate profile form for GET request
    if request.method == 'GET':
        profile_form.username.data = current_user.username
        profile_form.email.data = current_user.email
        
    return render_template('profile.html', profile_form=profile_form, password_form=password_form)


@auth_bp.route('/settings')
@login_required
def settings():
    """App/display settings page."""
    return render_template('settings.html')
