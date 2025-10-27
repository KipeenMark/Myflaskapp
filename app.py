import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_pymongo import PyMongo
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_mail import Mail, Message
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer
from bson import ObjectId
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this')
app.config['MONGO_URI'] = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/contact_app')

# Flask-Mail configuration
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', '1', 'yes']
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')

# Initialize extensions
mongo = PyMongo(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
mail = Mail(app)

# Initialize serializer for password reset tokens
serializer = URLSafeTimedSerializer(app.config['SECRET_KEY'])

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.password_hash = user_data['password']

@login_manager.user_loader
def load_user(user_id):
    user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
    if user_data:
        return User(user_data)
    return None

def get_user_by_email(email):
    return mongo.db.users.find_one({'email': email})

def get_user_by_username(username):
    return mongo.db.users.find_one({'username': username})

def create_user(username, email, password):
    password_hash = generate_password_hash(password)
    user_data = {
        'username': username,
        'email': email,
        'password': password_hash,
        'created_at': datetime.utcnow()
    }
    result = mongo.db.users.insert_one(user_data)
    return result.inserted_id

def create_contact(user_id, mobile_phone, email, address, registration_number):
    contact_data = {
        'user_id': user_id,
        'mobile_phone': mobile_phone,
        'email': email,
        'address': address,
        'registration_number': registration_number,
        'created_at': datetime.utcnow()
    }
    result = mongo.db.contacts.insert_one(contact_data)
    return result.inserted_id

def get_contacts_by_user(user_id):
    return list(mongo.db.contacts.find({'user_id': user_id}))

def search_contact_by_registration(registration_number, user_id):
    return mongo.db.contacts.find_one({
        'registration_number': registration_number,
        'user_id': user_id
    })

def send_reset_email(email, token):
    msg = Message(
        'Password Reset Request',
        sender=app.config['MAIL_USERNAME'],
        recipients=[email]
    )
    msg.body = f'''
    To reset your password, visit the following link:
    {url_for('reset_password', token=token, _external=True)}
    
    If you did not make this request, simply ignore this email.
    '''
    mail.send(msg)

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')
        
        # Check if user already exists
        if get_user_by_email(email):
            flash('Email already registered.', 'error')
            return render_template('register.html')
        
        if get_user_by_username(username):
            flash('Username already taken.', 'error')
            return render_template('register.html')
        
        # Create user
        try:
            create_user(username, email, password)
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        if not email or not password:
            flash('Please fill in all fields.', 'error')
            return render_template('login.html')
        
        user_data = get_user_by_email(email)
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password.', 'error')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        
        if not email:
            flash('Please enter your email address.', 'error')
            return render_template('forgot_password.html')
        
        user_data = get_user_by_email(email)
        if user_data:
            # Generate reset token
            token = serializer.dumps(email, salt='password-reset')
            try:
                send_reset_email(email, token)
                flash('Password reset link has been sent to your email.', 'success')
            except Exception as e:
                flash('Failed to send email. Please try again.', 'error')
        else:
            flash('Email not found.', 'error')
        
        return render_template('forgot_password.html')
    
    return render_template('forgot_password.html')

@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(token, salt='password-reset', max_age=3600)  # Token valid for 1 hour
    except:
        flash('Invalid or expired reset token.', 'error')
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if not password or not confirm_password:
            flash('All fields are required.', 'error')
            return render_template('reset_password.html', token=token)
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('reset_password.html', token=token)
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('reset_password.html', token=token)
        
        # Update password
        password_hash = generate_password_hash(password)
        mongo.db.users.update_one(
            {'email': email},
            {'$set': {'password': password_hash}}
        )
        
        flash('Password has been reset successfully!', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password.html', token=token)

@app.route('/dashboard', methods=['GET', 'POST'])
@login_required
def dashboard():
    if request.method == 'POST':
        mobile_phone = request.form['mobile_phone']
        email = request.form['email']
        address = request.form['address']
        registration_number = request.form['registration_number']
        
        if not all([mobile_phone, email, address, registration_number]):
            flash('All fields are required.', 'error')
            return render_template('dashboard.html')
        
        try:
            create_contact(current_user.id, mobile_phone, email, address, registration_number)
            flash('Contact saved successfully!', 'success')
        except Exception as e:
            flash('Failed to save contact. Please try again.', 'error')
        
        return redirect(url_for('dashboard'))
    
    # Get user's contacts for display
    contacts = get_contacts_by_user(current_user.id)
    return render_template('dashboard.html', contacts=contacts)

@app.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    contact = None
    if request.method == 'POST':
        registration_number = request.form['registration_number']
        
        if not registration_number:
            flash('Please enter a registration number.', 'error')
            return render_template('search.html')
        
        contact = search_contact_by_registration(registration_number, current_user.id)
        if contact:
            flash('Contact found!', 'success')
        else:
            flash('No contact found with that registration number.', 'error')
    
    return render_template('search.html', contact=contact)

if __name__ == '__main__':
    app.run(debug=True)