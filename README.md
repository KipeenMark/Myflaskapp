# Contact App - Flask MongoDB Application

A complete Flask web application with MongoDB integration for managing contacts with user authentication and password reset functionality.

## Features

- **User Authentication**: Registration, login, logout with Flask-Login
- **Password Reset**: Email-based password reset with secure tokens
- **Contact Management**: Add and search contacts by registration number
- **MongoDB Integration**: Uses Flask-PyMongo for database operations
- **Responsive UI**: Bootstrap-based templates with modern design
- **Session Management**: Secure user sessions with Flask-Login

## Prerequisites

- Python 3.7+
- MongoDB (local or cloud instance)
- Email account for password reset functionality

## Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up MongoDB**:
   - Install MongoDB locally or use MongoDB Atlas
   - Ensure MongoDB is running on `mongodb://localhost:27017`

4. **Configure environment variables**:
   - Copy `env_example.txt` to `.env`
   - Update the configuration values:
     ```bash
     SECRET_KEY=your-secret-key-change-this-in-production
     MONGO_URI=mongodb://localhost:27017/contact_app
     MAIL_SERVER=smtp.gmail.com
     MAIL_PORT=587
     MAIL_USE_TLS=true
     MAIL_USERNAME=your-email@gmail.com
     MAIL_PASSWORD=your-app-password
     ```

5. **Email Configuration** (for password reset):
   - For Gmail: Use App Password instead of regular password
   - Enable 2-factor authentication and generate App Password
   - For other providers: Adjust MAIL_SERVER and MAIL_PORT accordingly

## Running the Application

1. **Start MongoDB** (if running locally):
   ```bash
   mongod
   ```

2. **Run the Flask application**:
   ```bash
   python app.py
   ```

3. **Access the application**:
   - Open your browser and go to `http://localhost:5000`
   - Register a new account or login with existing credentials

## Database Structure

### Users Collection
```json
{
  "_id": ObjectId,
  "username": "string",
  "email": "string",
  "password": "hashed_string",
  "created_at": "datetime"
}
```

### Contacts Collection
```json
{
  "_id": ObjectId,
  "user_id": "string",
  "mobile_phone": "string",
  "email": "string",
  "address": "string",
  "registration_number": "string",
  "created_at": "datetime"
}
```

## Application Routes

- `/` - Home page (redirects to login or dashboard)
- `/register` - User registration (GET/POST)
- `/login` - User login (GET/POST)
- `/logout` - User logout
- `/forgot-password` - Password reset request (GET/POST)
- `/reset-password/<token>` - Password reset form (GET/POST)
- `/dashboard` - Contact management dashboard (GET/POST)
- `/search` - Contact search by registration number (GET/POST)

## Security Features

- Password hashing with Werkzeug
- Secure session management with Flask-Login
- CSRF protection with Flask-WTF
- Secure password reset tokens with itsdangerous
- Environment variable configuration for sensitive data

## Technologies Used

- **Backend**: Flask, Flask-PyMongo, Flask-Login, Flask-Mail
- **Database**: MongoDB
- **Security**: Werkzeug, itsdangerous
- **Frontend**: Bootstrap 5, Font Awesome icons
- **Configuration**: python-dotenv

## Troubleshooting

1. **MongoDB Connection Issues**:
   - Ensure MongoDB is running
   - Check MONGO_URI in your .env file
   - Verify network connectivity

2. **Email Issues**:
   - Check email credentials in .env file
   - For Gmail, ensure App Password is used
   - Verify SMTP settings for your email provider

3. **Import Errors**:
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

## Production Deployment

For production deployment:

1. Change SECRET_KEY to a secure random string
2. Use environment variables for all sensitive configuration
3. Set up proper MongoDB authentication
4. Configure HTTPS
5. Use a production WSGI server (e.g., Gunicorn)
6. Set up proper logging and monitoring

## License

This project is open source and available under the MIT License.

