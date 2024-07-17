from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

# app setup
app = Flask(__name__)
app.debug = True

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

@app.route("/")
def index():
    return render_template("index.html")

@app.route('/create_or_update_user', methods=['POST'])
def create_or_update_user():
    data = request.json
    # Check if user with this email already exists
    existing_user = User.query.filter_by(email=data['email'].strip()).first()
    
    if existing_user:
        # Update existing user
        existing_user.name = data['name'].strip()
        existing_user.education = data['education'].strip()
        existing_user.prof_title = data['prof_title'].strip()
        existing_user.experience = data['experience'].strip()
        existing_user.df_experience = data['df_experience'].strip()
        existing_user.llm_familiarity = data['llm_familiarity'].strip()
        existing_user.use_llm_in_work = data['use_llm_in_work'].strip()
        db.session.commit()
        return jsonify({'message': 'User updated successfully', 'user_id': existing_user.id}), 200
    else:
        # Create new user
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
        return jsonify({'message': 'User created successfully', 'user_id': new_user.id}), 201

# @app.route("/submit", methods=["POST"])
# def submit():
#     name = request.form['name']
#     age = request.form['age']
#     feedback = request.form['feedback']

#     response = Response(name=name, age=age, feedback=feedback) 
#     db.session.add(response)
#     db.session.commit()

#     return "Thank you for your feedback"

# @app.route("/results")
# def results():
#     responses = Response.query.all()
#     total_responses = len(responses)
#     average_age = round(sum([response.age for response in responses])/total_responses, 1)
#     unique_names = len(set([response.name for response in responses]))

#     return render_template("results.html", responses=responses, total_responses=total_responses, average_age=average_age, unique_names=unique_names)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()