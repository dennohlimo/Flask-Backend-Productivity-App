from flask import Flask, jsonify, request, session
from flask_migrate import Migrate
from flask_restful import Api, Resource
from models import User, StudyLog
from schemas import UserSchema, StudyLogSchema
from config import db, bcrypt
from marshmallow import ValidationError

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///auth.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "man-utd-secret-key"

db.init_app(app)
bcrypt.init_app(app)

migrate = Migrate(app, db)

api = Api(app)


@app.before_request
def check_if_logged_in():
    if request.endpoint == "login" or request.endpoint == "home":
        return
    
    if request.endpoint == "signup":
        return

    if not session.get("user_id"):
        return jsonify({"error": "Unauthorized"}), 401
  


class Home(Resource):
    def get(self):
        return {"message": "Welcome to my Study Log API"}

class Signup(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        if not username or not email or not password:
            return {"error": "Username, email and password are required"}, 400

        try:
            UserSchema().load({"username": username, "email": email})
        except ValidationError as error:
            return {"error": error.messages}, 400

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            return {"error": "Username or email already exists."}, 409

        user = User(username=username, email=email)
        user.password_hash = password

        db.session.add(user)
        db.session.commit()

        session.clear()
        session["user_id"] = user.id

        return UserSchema().dump(user), 201

class Login(Resource):
    def post(self):
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return {"Error": "Username and password are required."}, 400

        user = User.query.filter_by(username=username).first()

        if user and user.authenticate(password):
            session.clear()
            session["user_id"] = user.id

            return {
                "message": "Login successful.",
                "user": UserSchema().dump(user)
            },200
        return {"error": "Invalid username or password"}, 401

class Logout(Resource):
    def delete(self):
        session.clear()

        return {"message": "Successfully logged out"}, 200
    
class Me(Resource):
    def get(self):
        user_id = session.get("user_id")
        user = User.query.filter_by(id=user_id).first()

        if not user:
            session.clear()
            return {"error": "Unathorized"}, 401

        return UserSchema().dump(user), 200

class StudyLogs(Resource):
    def get(self):
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 5, type=int)

        pagination = StudyLog.query.filter_by(user_id=session["user_id"]).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total": pagination.total,
            "total_pages": pagination.pages,
            "items": StudyLogSchema(many=True).dump(pagination.items)
        }, 200

    def post(self):
        data = request.get_json(silent=True) or {}

        try:
            StudyLogSchema().load(data)
        except ValidationError as error:
            return {"error": error.messages}, 400

        log = StudyLog(
            topic=data["topic"],
            summary=data["summary"],
            user_id=session["user_id"]
        )

        db.session.add(log)
        db.session.commit()

        return StudyLogSchema().dump(log), 201

class StudyLogByID(Resource):
    def patch(self, id):

        log = StudyLog.query.filter_by(id=id, user_id=session["user_id"]).first()

        if not log:
            return {"error": "Study log not found"}, 404

        data = request.get_json(silent=True) or {}

        if not data:
            return {"error": "Send a topic or summary to update"}, 400

        try:
            StudyLogSchema().load(data, partial=True)
        except ValidationError as error:
            return {"error": error.messages}, 400

        if "topic" in data:
            log.topic = data["topic"]

        if "summary" in data:
            log.summary = data["summary"]

        db.session.commit()
        return StudyLogSchema().dump(log), 200

    def delete(self, id):
        log = StudyLog.query.filter_by(id=id, user_id=session["user_id"]).first()

        if not log:
            return {"error": "Study log not found"}, 404

        db.session.delete(log)
        db.session.commit()

        return {"message": "Study log deleted"}, 200
    




api.add_resource(Home, "/", "/home", endpoint="home")
api.add_resource(Signup, "/signup", endpoint="signup")
api.add_resource(Login, "/login", endpoint="login")
api.add_resource(Logout, "/logout", endpoint="logout")
api.add_resource(Me, "/me", endpoint="me")
api.add_resource(StudyLogs, "/study_logs", endpoint="study_logs")
api.add_resource(StudyLogByID, "/study_logs/<int:id>")

if __name__ == "__main__":
    app.run(debug=True, port=5555)