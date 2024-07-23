from flask import Flask, flash, redirect, render_template, request, url_for, session
from flask_sqlalchemy import SQLAlchemy
import random
import secrets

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

# routes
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
        if gender_input == 'Prefer to self-describe':
            gender_input = data.get('gender_self_describe', '').strip()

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
        db.session.commit()
        user_id = new_user.id
        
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
        # Create a new Survey entry
        new_survey = Survey(
            user_id=session.get('user_id'),
            scenario="Open question",
            user_prompt=user_prompt,
            token=generate_unique_token() 
        )
        db.session.add(new_survey)
        db.session.commit()
        # Get LLM responses
        llm_responses = mock_llm_response(user_prompt)
        # Shuffle responses
        random.shuffle(llm_responses)
        # Store in session for the next step
        session['llm_responses'] = llm_responses
        
        return redirect(url_for('rate_responses', token=new_survey.token))
    
    return render_template('survey.html')

@app.route('/rate_responses/<token>', methods=['GET', 'POST'])
def rate_responses(token):
    survey = Survey.query.filter_by(token=token).first_or_404()
    check_user_session()
    # Check if the current user is authorized to access this survey
    if survey.user_id != session.get('user_id'):
        # flash("You are not authorized to access this survey", "error")
        return redirect(url_for('survey_page'))
    
    if request.method == 'POST':
        # Process ratings and save to database
        for i in range(3):
            response = session['llm_responses'][i]
            usefulness = request.form[f'usefulness_{i}']
            correctness = request.form[f'correctness_{i}']
            relevance = request.form[f'relevance_{i}']
            
            llm_response = LLMResponse(
                survey_id=survey.id,
                llm_response=response,
                llm_type='RAFT',
                usefulness=usefulness,
                relevance=relevance,
                correctness=correctness
            )
            db.session.add(llm_response)
        
        db.session.commit()
        flash("Thank you for your ratings!", "success")
        return redirect(url_for('survey_page'))
    
    llm_responses = session.get('llm_responses')
    
    if not llm_responses:
        return redirect(url_for('survey_page'))
    
    return render_template('rate_responses.html', survey=survey, llm_responses=llm_responses)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()