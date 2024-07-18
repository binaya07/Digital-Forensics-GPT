from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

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
    name = db.Column(db.String, nullable=False)
    email = db.Column(db.String, unique=True, nullable=False)
    education = db.Column(db.String, nullable=False)
    prof_title = db.Column(db.String, nullable=False)
    experience = db.Column(db.Integer, nullable=False)
    df_experience = db.Column(db.String, nullable=False)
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
    usefulness = db.Column(db.String, nullable=False)
    relevance = db.Column(db.Text, nullable=False)
    correctness = db.Column(db.String, nullable=False)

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
        # check if user with this email already exists
        existing_user = User.query.filter_by(email=data['email'].strip()).first()

        if existing_user:
            # update existing user
            existing_user.name = data['name'].strip()
            existing_user.education = data['education'].strip()
            existing_user.prof_title = data['prof_title'].strip()
            existing_user.experience = data['experience'].strip()
            existing_user.df_experience = data['df_experience'].strip()
            existing_user.llm_familiarity = data['llm_familiarity'].strip()
            existing_user.use_llm_in_work = data['use_llm_in_work'].strip()
            db.session.commit()
            user_id = existing_user.id
        else:
            # create new user
            new_user = User(
                name=data['name'].strip(),
                email=data['email'].strip(),
                education=data['education'].strip(),
                prof_title=data['prof_title'].strip(),
                experience=data['experience'].strip(),
                df_experience=data['df_experience'].strip(),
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

@app.route('/survey/<int:user_id>')
def survey_page(user_id):
    # Implement your survey page logic here
    return f"Survey page for user {user_id}"  # Placeholder return

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()