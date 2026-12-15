from app import app, db, Tutors

tutors = [
    Tutors(tutor_name="John Doe", office="Newcastle", email="john.doe@uni.ac.uk"),
    Tutors(tutor_name="Jill Don", office="Newcastle", email="jill.don@uni.ac.uk"),
    Tutors(tutor_name="Peter Pan", office="London", email="peter.pan@uni.ac.uk"),
    Tutors(tutor_name="Sarah Wally", office="Sunderland", email="sarah.wally@uni.ac.uk"),
]

with app.app_context():
    if Tutors.query.count() == 0:
        db.session.add_all(tutors)
        db.session.commit()
        print(f"Added {len(tutors)} tutors")
    else:
        print("Tutors already exist, nothing added")