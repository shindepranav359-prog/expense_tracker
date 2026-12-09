from datetime import date
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, FloatField, SelectField, DateField, TextAreaField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, NumberRange
from models import User

class RegisterForm(FlaskForm):
    """Form for user registration."""
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=4, max=25, message="Username must be between 4 and 25 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Invalid email address format."),
        Length(max=120, message="Email must be under 120 characters.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required."),
        Length(min=6, message="Password must be at least 6 characters long.")
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(message="Please confirm your password."),
        EqualTo('password', message="Passwords must match.")
    ])
    submit = SubmitField('Sign Up')

    def validate_username(self, username):
        """Custom validator to check if username is already taken."""
        user = User.query.filter_by(username=username.data.strip()).first()
        if user:
            raise ValidationError('Username is already taken. Please choose another one.')

    def validate_email(self, email):
        """Custom validator to check if email is already registered."""
        user = User.query.filter_by(email=email.data.strip().lower()).first()
        if user:
            raise ValidationError('Email address is already registered.')


class LoginForm(FlaskForm):
    """Form for logging in."""
    username_or_email = StringField('Username or Email', validators=[
        DataRequired(message="Username or Email is required.")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required.")
    ])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')


class IncomeForm(FlaskForm):
    """Form for adding or editing an income transaction."""
    amount = FloatField('Amount', validators=[
        DataRequired(message="Amount is required."),
        NumberRange(min=0.01, message="Amount must be greater than zero.")
    ])
    category = SelectField('Category', choices=[
        ('Salary', 'Salary'),
        ('Business', 'Business'),
        ('Freelancing', 'Freelancing'),
        ('Investment', 'Investment'),
        ('Gift', 'Gift'),
        ('Other', 'Other')
    ], validators=[DataRequired(message="Please select a category.")])
    description = TextAreaField('Description', validators=[
        Length(max=200, message="Description must be under 200 characters.")
    ])
    date = DateField('Date', default=date.today, validators=[
        DataRequired(message="Please select a date.")
    ])
    submit = SubmitField('Save Income')


class ExpenseForm(FlaskForm):
    """Form for adding or editing an expense transaction."""
    amount = FloatField('Amount', validators=[
        DataRequired(message="Amount is required."),
        NumberRange(min=0.01, message="Amount must be greater than zero.")
    ])
    category = SelectField('Category', choices=[
        ('Food', 'Food'),
        ('Shopping', 'Shopping'),
        ('Travel', 'Travel'),
        ('Bills', 'Bills'),
        ('Rent', 'Rent'),
        ('Entertainment', 'Entertainment'),
        ('Healthcare', 'Healthcare'),
        ('Education', 'Education'),
        ('Other', 'Other')
    ], validators=[DataRequired(message="Please select a category.")])
    description = TextAreaField('Description', validators=[
        Length(max=200, message="Description must be under 200 characters.")
    ])
    date = DateField('Date', default=date.today, validators=[
        DataRequired(message="Please select a date.")
    ])
    submit = SubmitField('Save Expense')


class BudgetForm(FlaskForm):
    """Form for setting/updating a monthly budget."""
    month = SelectField('Month', choices=[
        ('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
        ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'),
        ('9', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], validators=[DataRequired(message="Please select a month.")])
    
    # Pre-populate years from current year to current year + 5
    year = SelectField('Year', choices=[
        (str(y), str(y)) for y in range(date.today().year - 1, date.today().year + 6)
    ], validators=[DataRequired(message="Please select a year.")])
    
    budget_amount = FloatField('Budget Amount', validators=[
        DataRequired(message="Budget amount is required."),
        NumberRange(min=0.01, message="Budget amount must be greater than zero.")
    ])
    submit = SubmitField('Set Budget')


class ProfileForm(FlaskForm):
    """Form for updating username and email address."""
    username = StringField('Username', validators=[
        DataRequired(message="Username is required."),
        Length(min=4, max=25, message="Username must be between 4 and 25 characters.")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email address is required."),
        Email(message="Invalid email address format."),
        Length(max=120, message="Email must be under 120 characters.")
    ])
    submit = SubmitField('Update Profile')

    def __init__(self, original_username, original_email, *args, **kwargs):
        super(ProfileForm, self).__init__(*args, **kwargs)
        self.original_username = original_username
        self.original_email = original_email

    def validate_username(self, username):
        if username.data.strip() != self.original_username:
            user = User.query.filter_by(username=username.data.strip()).first()
            if user:
                raise ValidationError('Username is already taken. Please choose another one.')

    def validate_email(self, email):
        if email.data.strip().lower() != self.original_email.lower():
            user = User.query.filter_by(email=email.data.strip().lower()).first()
            if user:
                raise ValidationError('Email address is already registered.')


class ChangePasswordForm(FlaskForm):
    """Form for changing user passwords."""
    old_password = PasswordField('Current Password', validators=[
        DataRequired(message="Current password is required.")
    ])
    new_password = PasswordField('New Password', validators=[
        DataRequired(message="New password is required."),
        Length(min=6, message="Password must be at least 6 characters long.")
    ])
    confirm_new_password = PasswordField('Confirm New Password', validators=[
        DataRequired(message="Please confirm your new password."),
        EqualTo('new_password', message="Passwords must match.")
    ])
    submit = SubmitField('Change Password')
