from flask import Flask, flash, jsonify, redirect, render_template, request, url_for, session
from flask_sqlalchemy import SQLAlchemy
import random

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
        
        new_user = User(
            race = data['race'].strip(),
            gender = data['gender'].strip(),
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
        
        return redirect(url_for('survey_page', user_id=user_id))
    
    except Exception as e:
        db.session.rollback()
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('register_form'))

@app.route('/survey/<int:user_id>', methods=['GET', 'POST'])
def survey_page(user_id):
    if request.method == 'POST':
        user_prompt = request.form['user_prompt']
        # Create a new Survey entry
        new_survey = Survey(
            user_id=user_id,
            scenario="Open question",
            user_prompt=user_prompt
        )
        db.session.add(new_survey)
        db.session.commit()
        # Get LLM responses
        llm_responses = mock_llm_response(user_prompt)
        # Shuffle responses
        random.shuffle(llm_responses)
        # Store in session for the next step
        session['survey_id'] = new_survey.id
        session['llm_responses'] = llm_responses
        
        return redirect(url_for('rate_responses', survey_id=new_survey.id))
    
    return render_template('survey.html', user_id=user_id)

@app.route('/rate_responses/<int:survey_id>', methods=['GET', 'POST'])
def rate_responses(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    
    if request.method == 'POST':
        # Process ratings and save to database
        for i in range(3):
            response = session['llm_responses'][i]
            usefulness = request.form[f'usefulness_{i}']
            correctness = request.form[f'correctness_{i}']
            relevance = request.form[f'relevance_{i}']
            
            llm_response = LLMResponse(
                survey_id=survey_id,
                llm_response=response,
                usefulness=usefulness,
                relevance=relevance,
                correctness=correctness
            )
            db.session.add(llm_response)
        
        db.session.commit()
        flash("Thank you for your ratings!", "success")
        return redirect(url_for('survey_page', user_id=survey.user_id))
    
    llm_responses = session.get('llm_responses')
    
    if not llm_responses:
        return redirect(url_for('survey_page', user_id=survey.user_id))
    
    return render_template('rate_responses.html', survey=survey, llm_responses=llm_responses)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()