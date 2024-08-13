from datetime import datetime
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import random
import secrets
import pandas as pd

from form_options import countries, languages, scenario_descs, scenario_titles
from run_pipeline import get_model_responses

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


class TimestampMixin(object):
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

# models
class User(TimestampMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    country = db.Column(db.String, nullable=False)
    language = db.Column(db.String, nullable=False)
    race = db.Column(db.String, nullable=False)
    gender = db.Column(db.String, nullable=False)
    age = db.Column(db.String, nullable=False)
    education = db.Column(db.String, nullable=False)
    employment_category = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)
    df_experience_time = db.Column(db.String, nullable=False)
    llm_familiarity = db.Column(db.String, nullable=False)
    use_llm_in_work = db.Column(db.String, nullable=False)

class Scenario(TimestampMixin, db.Model):
    __tablename__ = "scenarios"
    id = db.Column(db.Integer, primary_key = True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    scenario = db.Column(db.String, nullable=False)
    scenario_similarity = db.Column(db.String, nullable=False)
    # comment = db.Column(db.Text)
    # best_response = db.Column(db.String)
    # token = db.Column(db.String(64), unique=True, nullable=False)

class PromptResponse(TimestampMixin, db.Model):
    __tablename__ = "prompt_responses"
    id = db.Column(db.Integer, primary_key = True)
    scenario_id = db.Column(db.Integer, db.ForeignKey('scenarios.id'), nullable=False)
    user_prompt = db.Column(db.Text, nullable=False)
    llm_response = db.Column(db.Text, nullable=False)
    llm_type = db.Column(db.String)
    usefulness = db.Column(db.String, nullable=False)
    relevance = db.Column(db.Text, nullable=False)
    correctness = db.Column(db.String, nullable=False)
    citation = db.Column(db.String, nullable=False)
    improved_understanding = db.Column(db.String, nullable=False)
    additional_remarks = db.Column(db.Text, nullable=False)

def generate_unique_token():
    while True:
        token = secrets.token_urlsafe(32)
        if not Scenario.query.filter_by(token=token).first():
            return token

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
    session.clear()
    return render_template('welcome.html')

@app.route('/register', methods=['GET'])
def register_form():
    return render_template('user_form.html', countries=countries, languages=languages)

@app.route('/create_or_update_user', methods=['POST'])
def create_or_update_user():
    try:
        data = request.form
        
        language_input = data['language'].strip()
        country_input = data['country'].strip()
        gender_input = data['gender'].strip()
        race_input = data['race'].strip()
        employment_category_input = data['employment_category'].strip()
        occupation_input = data['occupation'].strip()

        if language_input == 'Other':
            language_input = data.get('language_other', '').strip()
        
        if country_input == 'Other':
            country_input = data.get('country_other', '').strip()

        if gender_input == 'Self-describe':
            gender_input = data.get('gender_self_describe', '').strip()
        
        if race_input == 'Other':
            race_input = data.get('race_other', '').strip()
        
        if employment_category_input == 'Other':
            employment_category_input = data.get('employment_category_other', '').strip()
        
        if occupation_input == 'Other':
            occupation_input = data.get('occupation_other', '').strip()

        # Check for existing user session
        user_id = session.get('user_id')
        if user_id:
            # Update existing user
            user = User.query.get(user_id)
            if user:
                user.race = race_input
                user.gender = gender_input
                user.language = language_input
                user.country = country_input
                user.age = data['age'].strip()
                user.education = data['education'].strip()
                user.employment_category = employment_category_input
                user.occupation = occupation_input
                user.df_experience_time = data['df_experience_time'].strip()
                user.llm_familiarity = data['llm_familiarity'].strip()
                user.use_llm_in_work = data['use_llm_in_work'].strip()
            else:
                # flash("User not found. Creating a new user.", "warning")
                user_id = None
        if not user_id:
            new_user = User(
                race = race_input,
                gender = gender_input,
                language = language_input,
                country = country_input,
                age = data['age'].strip(),
                education = data['education'].strip(),
                employment_category = employment_category_input,
                occupation = occupation_input,
                df_experience_time = data['df_experience_time'].strip(),               
                llm_familiarity=data['llm_familiarity'].strip(),
                use_llm_in_work=data['use_llm_in_work'].strip()
            )
            db.session.add(new_user)
            db.session.flush()
            user_id = new_user.id
        
        db.session.commit()
        session['user_id'] = user_id

        return redirect(url_for('survey_description'))
    
    except Exception as e:
        db.session.rollback()
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('register_form'))

@app.route('/survey_description')
def survey_description():
    return render_template('survey_description.html')

@app.route('/scenario', methods=['GET', 'POST'])
def scenario():
    user_id = session.get('user_id')
    if not user_id:
        # flash("Please fill ou", "error")
        return redirect(url_for('register_form'))
    
    scenario_num = session.get('scenario_num')
    if not scenario_num:
        scenario_num = 1
        session['scenario_num'] = scenario_num

    if request.method == 'POST':
        scenario_similarity = request.form['similarity']
        scenario_id = session.get('scenario_id')

        try:   
            if scenario_id:
                # Update existing scenario
                existing_scenario = Scenario.query.get(scenario_id)
                if existing_scenario:
                    existing_scenario.scenario_similarity = scenario_similarity
                    db.session.commit()
                else:
                    scenario_id = None
            
            if not scenario_id:
                new_scenario = Scenario(
                    user_id=user_id,
                    scenario=scenario_num,
                    scenario_similarity=scenario_similarity
                )
                db.session.add(new_scenario)
                db.session.flush()
                scenario_id = new_scenario.id
                db.session.commit()
                
                session['scenario_id'] = scenario_id
                session['prompt_num'] = 1
            return redirect(url_for('prompt'))
        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred: {str(e)}", "error")
            return redirect(url_for('scenario'))
        
    return render_template('scenario.html', number=scenario_num, title=scenario_titles[scenario_num], description=scenario_descs[scenario_num])

@app.route('/prompt', methods=['GET', 'POST'])
def prompt():
    user_id = session.get('user_id')
    if not user_id:
        # flash("Please fill ou", "error")
        return redirect(url_for('register_form'))
    scenario_id = session.get('scenario_id')
    if not scenario_id:
        # flash("Please fill ou", "error")
        return redirect(url_for('scenario'))
    
    prompt_num = session.get("prompt_num")
    scenario_num = session.get("scenario_num")
    if prompt_num >= 6:
        if scenario_num == 1:
            session.pop('scenario_id', None)
            session['scenario_num'] = 2
            return redirect(url_for('scenario'))
        else:
            return redirect(url_for('end_survey'))
    
    if request.method == 'POST':
        user_prompt = request.form['user_prompt']
        # Get LLM responses
        llm_responses = get_model_responses(user_prompt)

        # print(llm_responses)

        model_response_pairs = list(llm_responses.items())
        random.shuffle(model_response_pairs)

        # Store necessary information in session
        session['user_prompt'] = user_prompt
        session['model_response_pairs'] = model_response_pairs
        
        # Generate a unique token for this survey
        # token = generate_unique_token()
        # session['survey_token'] = token
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'redirect': url_for('rate_responses')})
        else:
            return redirect(url_for('rate_responses'))
        
    return render_template('prompt.html', prompt_num=prompt_num, scenario_num=scenario_num, title=scenario_titles[scenario_num], description=scenario_descs[scenario_num])

@app.route('/rate_responses', methods=['GET', 'POST'])
def rate_responses():
    if not session.get("user_prompt"):
        return redirect(url_for('prompt'))
    
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('register_form'))
    
    scenario_id = session.get('scenario_id')
    if not scenario_id:
        return redirect(url_for('scenario'))
    
    # Check if the token in the URL matches the one in the session
    # if token != session.get('survey_token'):
    #     flash("Invalid or expired survey link", "error")
    #     return redirect(url_for('survey_page'))
    
    if request.method == 'POST':
        try:          
            # Process ratings and save PromptResponses to database
            for i, model_response_pair in enumerate(session.get('model_response_pairs', [])):
                usefulness = request.form[f'usefulness_{i}']
                correctness = request.form[f'correctness_{i}']
                relevance = request.form[f'relevance_{i}']
                citation = request.form[f'citation_{i}']
                improved_understanding = request.form[f'improved_understanding_{i}']
                additional_remarks = request.form[f'additional_remarks_{i}']
                
                prompt_response = PromptResponse(
                    scenario_id=scenario_id,
                    user_prompt=session.get('user_prompt'),
                    llm_response=model_response_pair[1],
                    llm_type=model_response_pair[0],
                    usefulness=usefulness,
                    relevance=relevance,
                    correctness=correctness,
                    citation=citation,
                    improved_understanding=improved_understanding,
                    additional_remarks=additional_remarks
                )
                db.session.add(prompt_response)
            
            db.session.commit()
            
            # Clear session data
            session.pop('user_prompt', None)
            session.pop('model_response_pairs', None)
            session['prompt_num'] = session.get("prompt_num") + 1
            # session.pop('survey_token', None)
            
            flash("Thank you for your ratings!", "success")
            return redirect(url_for('prompt'))
        
        except Exception as e:
            db.session.rollback()
            flash(f"An error occurred: {str(e)}", "error")
            return redirect(url_for('prompt'))
    
    model_response_pairs = session.get('model_response_pairs')
    
    if not model_response_pairs:
        flash("No responses to rate. Please start a new prompt.", "error")
        return redirect(url_for('prompt'))
    
    user_prompt=session.get('user_prompt')
    return render_template('rate_responses.html', user_prompt=user_prompt, model_response_pairs=model_response_pairs)

@app.route('/survey_choice', methods=['GET'])
def survey_choice():
    user_id = session.get('user_id')
    if not user_id:
        # flash("Please fill ou", "error")
        return redirect(url_for('register_form'))
    return render_template('survey_choice.html')

@app.route('/end_survey')
def end_survey():
    session.clear() 
    flash("Thank you for participating in the survey!", "success")
    return render_template('end_survey.html')

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()