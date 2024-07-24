from flask import Flask, flash, redirect, render_template, request, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import random
import secrets
import pandas as pd

# app setup
app = Flask(__name__)
app.debug = True
app.secret_key = 'temp'

# adding configurations for using a sqlite database
db_name = "forensicllm.db"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + db_name
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
# creating an SQLAlchemy instance
db = SQLAlchemy(app)

# Make sessions non-permanent by default
@app.before_request
def make_session_temporary():
    session.permanent = False

# Use HTTPS only (recommended for production)
app.config['SESSION_COOKIE_SECURE'] = True
# Prevent the cookie from being accessed through client side script
app.config['SESSION_COOKIE_HTTPONLY'] = True
# Set SameSite flag
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

ADMIN_PASSWORD = "pft5151oklahoma"  # Replace with a secure password

# models
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    race = db.Column(db.String, nullable=False)
    gender = db.Column(db.String, nullable=False)
    age = db.Column(db.String, nullable=False)
    education = db.Column(db.String, nullable=False)
    employment_category = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)
    df_experience_time = db.Column(db.String, nullable=False)
    llm_familiarity = db.Column(db.String, nullable=False)
    use_llm_in_work = db.Column(db.String, nullable=False)

class Survey(db.Model):
    __tablename__ = "surveys"
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scenario = db.Column(db.Text, nullable=False)
    user_prompt = db.Column(db.Text, nullable=False)
    comment = db.Column(db.Text)
    best_response = db.Column(db.String)
    token = db.Column(db.String(64), unique=True, nullable=False)

class LLMResponse(db.Model):
    __tablename__ = "llm_responses"
    id = db.Column(db.Integer, primary_key = True)
    survey_id = db.Column(db.Integer, db.ForeignKey('surveys.id'), nullable=False)
    llm_response = db.Column(db.Text, nullable=False)
    llm_type = db.Column(db.String)
    usefulness = db.Column(db.String, nullable=False)
    relevance = db.Column(db.Text, nullable=False)
    correctness = db.Column(db.String, nullable=False)

def mock_llm_response(prompt):
    """Mock function to simulate LLM responses"""
    responses = [
        f"This is the first model's response to: {prompt}",
        f"Here's what the second model thinks about: {prompt}",
        f"The third model's take on: {prompt}"
    ]
    return responses

def generate_unique_token():
    while True:
        token = secrets.token_urlsafe(32)
        if not Survey.query.filter_by(token=token).first():
            return token

def check_user_session():
    user_id = session.get('user_id')
    if not user_id:
        # flash("Please fill ou", "error")
        return redirect(url_for('register_form'))

# admin routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form['password']
        if password == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect(url_for('admin_panel'))
        else:
            flash("Incorrect password", "error")
    return render_template('admin_login.html')

@app.route('/admin', methods=['GET', 'POST'])
def admin_panel():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))

    results = None
    if request.method == 'POST':
        query = request.form['query']
        try:
            with db.engine.connect() as connection:
                result = connection.execute(text(query))
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                results = df.to_html(classes='table table-striped')
        except Exception as e:
            flash(f"Error executing query: {str(e)}", "error")

    return render_template('admin_panel.html', results=results)

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect(url_for('welcome'))

# user routes
@app.route('/')
def welcome():
    return render_template('welcome.html')

@app.route('/register', methods=['GET'])
def register_form():
    return render_template('user_form.html')

@app.route('/create_or_update_user', methods=['POST'])
def create_or_update_user():
    try:
        data = request.form
        
        gender_input = data['gender'].strip()
        if gender_input == 'self-describe':
            gender_input = data.get('gender_self_describe', '').strip()

        # Check for existing user session
        user_id = session.get('user_id')
        if user_id:
            # Update existing user
            user = User.query.get(user_id)
            if user:
                user.race = data['race'].strip()
                user.gender = gender_input
                user.age = data['age'].strip()
                user.education = data['education'].strip()
                user.employment_category = data['employment_category'].strip()
                user.occupation = data['occupation'].strip()
                user.df_experience_time = data['df_experience_time'].strip()
                user.llm_familiarity = data['llm_familiarity'].strip()
                user.use_llm_in_work = data['use_llm_in_work'].strip()
            else:
                # flash("User not found. Creating a new user.", "warning")
                user_id = None
        if not user_id:
            new_user = User(
                race = data['race'].strip(),
                gender = gender_input,
                age = data['age'].strip(),
                education = data['education'].strip(),
                employment_category = data['employment_category'].strip(),
                occupation = data['occupation'].strip(),
                df_experience_time = data['df_experience_time'].strip(),               
                llm_familiarity=data['llm_familiarity'].strip(),
                use_llm_in_work=data['use_llm_in_work'].strip()
            )
            db.session.add(new_user)
            db.session.flush()
            user_id = new_user.id
        
        db.session.commit()
        session['user_id'] = user_id

        return redirect(url_for('survey_page'))
    
    except Exception as e:
        db.session.rollback()
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('register_form'))

@app.route('/survey', methods=['GET', 'POST'])
def survey_page():
    check_user_session()
    if request.method == 'POST':
        user_prompt = request.form['user_prompt']
        scenario = "Open question"  # You can modify this if needed
        
        # Get LLM responses
        llm_responses = mock_llm_response(user_prompt)
        # Shuffle responses
        random.shuffle(llm_responses)
        # Store necessary information in session
        session['user_prompt'] = user_prompt
        session['scenario'] = scenario
        session['llm_responses'] = llm_responses
        
        # Generate a unique token for this survey
        token = generate_unique_token()
        session['survey_token'] = token
        
        return redirect(url_for('rate_responses', token=token))
    
    return render_template('survey.html')

@app.route('/rate_responses/<token>', methods=['GET', 'POST'])
def rate_responses(token):
    check_user_session()
    
    # Check if the token in the URL matches the one in the session
    if token != session.get('survey_token'):
        flash("Invalid or expired survey link", "error")
        return redirect(url_for('survey_page'))
    
    if request.method == 'POST':
        try:
            # Create a new Survey entry
            new_survey = Survey(
                user_id=session.get('user_id'),
                scenario=session.get('scenario'),
                user_prompt=session.get('user_prompt'),
                token=token
            )
            db.session.add(new_survey)
            db.session.flush()  # This assigns an ID to new_survey without committing
            
            # Process ratings and save LLMResponses to database
            for i, response in enumerate(session.get('llm_responses', [])):
                usefulness = request.form[f'usefulness_{i}']
                correctness = request.form[f'correctness_{i}']
                relevance = request.form[f'relevance_{i}']
                
                llm_response = LLMResponse(
                    survey_id=new_survey.id,
                    llm_response=response,
                    llm_type='RAFT',
                    usefulness=usefulness,
                    relevance=relevance,
                    correctness=correctness
                )
                db.session.add(llm_response)
            
            db.session.commit()
            
            # Clear session data
            session.pop('user_prompt', None)
            session.pop('scenario', None)
            session.pop('llm_responses', None)
            session.pop('survey_token', None)
            
            flash("Thank you for your ratings!", "success")
            return redirect(url_for('survey_page'))
        
        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred: {str(e)}", "error")
            return redirect(url_for('survey_page'))
    
    llm_responses = session.get('llm_responses')
    
    if not llm_responses:
        flash("No responses to rate. Please start a new survey.", "error")
        return redirect(url_for('survey_choice'))
    
    user_prompt=session.get('user_prompt')
    return render_template('rate_responses.html', user_prompt=user_prompt, token=token, llm_responses=llm_responses)

@app.route('/survey_choice', methods=['GET'])
def survey_choice():
    check_user_session()
    return render_template('survey_choice.html')

@app.route('/end_survey')
def end_survey():
    session.clear()  # This clears all session data, including user_id
    flash("Thank you for participating in the survey!", "success")
    return redirect(url_for('welcome'))

# @app.route('/survey', methods=['GET', 'POST'])
# def survey_page():
#     check_user_session()
#     if request.method == 'POST':
#         user_prompt = request.form['user_prompt']
#         # Create a new Survey entry
#         new_survey = Survey(
#             user_id=session.get('user_id'),
#             scenario="Open question",
#             user_prompt=user_prompt,
#             token=generate_unique_token() 
#         )
#         db.session.add(new_survey)
#         db.session.commit()
#         # Get LLM responses
#         llm_responses = mock_llm_response(user_prompt)
#         # Shuffle responses
#         random.shuffle(llm_responses)
#         # Store in session for the next step
#         session['llm_responses'] = llm_responses
        
#         return redirect(url_for('rate_responses', token=new_survey.token))
    
#     return render_template('survey.html')

# @app.route('/rate_responses/<token>', methods=['GET', 'POST'])
# def rate_responses(token):
#     survey = Survey.query.filter_by(token=token).first_or_404()
#     check_user_session()
#     # Check if the current user is authorized to access this survey
#     if survey.user_id != session.get('user_id'):
#         # flash("You are not authorized to access this survey", "error")
#         return redirect(url_for('survey_page'))
    
#     if request.method == 'POST':
#         # Process ratings and save to database
#         for i in range(3):
#             response = session['llm_responses'][i]
#             usefulness = request.form[f'usefulness_{i}']
#             correctness = request.form[f'correctness_{i}']
#             relevance = request.form[f'relevance_{i}']
            
#             llm_response = LLMResponse(
#                 survey_id=survey.id,
#                 llm_response=response,
#                 llm_type='RAFT',
#                 usefulness=usefulness,
#                 relevance=relevance,
#                 correctness=correctness
#             )
#             db.session.add(llm_response)
        
#         db.session.commit()
#         flash("Thank you for your ratings!", "success")
#         return redirect(url_for('survey_page'))
    
#     llm_responses = session.get('llm_responses')

#     if not llm_responses:
#         return redirect(url_for('survey_page'))
    
#     return render_template('rate_responses.html', survey=survey, llm_responses=llm_responses)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()