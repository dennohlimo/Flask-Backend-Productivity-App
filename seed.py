from app import app
from config import db
from models import User, StudyLog
from faker import Faker

fake = Faker()

with app.app_context():
    db.session.query(StudyLog).delete()
    db.session.query(User).delete()
    db.session.commit()

    users = []

    for _ in range(10):
        user = User(username=fake.unique.user_name(), email=fake.unique.safe_email())
        user.password_hash = "password123"
        users.append(user)

    db.session.add_all(users)

    for user in users:
        for _ in range(5):
            log = StudyLog(
                topic=fake.sentence(nb_words=3),
                summary=fake.paragraph(nb_sentences=2),
                user=user
            )
            db.session.add(log)

    db.session.commit()

    for user in users:
        print(user.username)

    print("Seeding complete!")