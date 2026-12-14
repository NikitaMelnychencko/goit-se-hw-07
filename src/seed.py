import faker
from random import randint, choice
from models import Students, session, Groups, Teachers, Subjects, Grades

# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker


# engine = create_engine('sqlite:///school.db', echo=False)
# DBSession = sessionmaker(bind=engine)
# session = DBSession()

NUMBER_STUDENTS = 50
NUMBER_TEACHERS = 5
NUMBER_GROUPS = 3
NUMBER_SUBJECTS = 8
NUMBER_GRADES = 20


def generate_fake_data():
    fake_teachers = []  # here we will store teachers
    fake_students = []  # here we will store students

    fake_data = faker.Faker()

    # Create users with unique emails
    fullnames = set()
    emails = set()
    for _ in range(NUMBER_STUDENTS):
        while True:
            fullname = fake_data.name()
            email = fake_data.email()
            if fullname not in fullnames and email not in emails:
                break
        fullnames.add(fullname)
        emails.add(email)
        group_id = randint(1, NUMBER_GROUPS)
        fake_students.append((fullname, email, group_id))

    for _ in range(NUMBER_TEACHERS):
        while True:
            fullname = fake_data.name()
            email = fake_data.email()
            if fullname not in fullnames and email not in emails:
                break
        fullnames.add(fullname)
        emails.add(email)
        fake_teachers.append((fullname, email))

    fake_subjects = []  # here we will store subjects
    fake_grades = []  # here we will store grades
    for_users = []

    for n in range(NUMBER_SUBJECTS):
        fullname = f"Subject {n+1}"
        teacher_id = randint(1, NUMBER_TEACHERS)
        group_id = (n % NUMBER_GROUPS) + 1
        fake_subjects.append((fullname, teacher_id, group_id))


    return  fake_teachers, fake_students, fake_subjects


def fake_grades(subjects, students):
    fake_grades = []
    for student_id in range(NUMBER_STUDENTS):
        for _ in range(NUMBER_GRADES):
            current_student = students[student_id]
            current_subject = list(filter(lambda x: x[2] == current_student[2], subjects))
            subject_id = subjects.index(choice(current_subject)) + 1
            grade = randint(1, 100)
            fake_data = faker.Faker()
            date = fake_data.date_object()
            fake_grades.append((student_id + 1, subject_id, grade, date))
    return fake_grades

def insert_data_to_db(teachers, students, subjects, grades):
    session.query(Grades).delete()
    session.query(Subjects).delete()
    session.query(Students).delete()
    session.query(Teachers).delete()
    session.query(Groups).delete()
    session.add_all(Groups(name=name) for name in ("Group 1", "Group 2", "Group 3"))
    session.add_all(
        Students(fullname=s[0], email=s[1], group_id=s[2]) for s in students
    )
    session.add_all(
        Teachers(fullname=t[0], email=t[1]) for t in teachers
    )
    session.add_all(
        Subjects(name=s[0], teacher_id=s[1], group_id=s[2]) for s in subjects
    )
    session.add_all(
        Grades(student_id=g[0], subject_id=g[1], grade=g[2], date=g[3]) for g in grades
    )
    session.commit()


if __name__ == "__main__":
    try:
        teachers, students, subjects = generate_fake_data()
        grades = fake_grades(subjects, students)
        insert_data_to_db(teachers, students, subjects, grades)

    except Exception as e:
        print(e)
        session.rollback()
    finally:
        session.close()
