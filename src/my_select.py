from sqlalchemy import create_engine, Integer, String, ForeignKey, select, Text, and_, desc, func
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column, relationship
from models import Students, session, Groups, Teachers, Subjects, Grades


def select_top_5_students_by_average_grade():
    """
    Query top 5 students by average grade
    :return: rows top 5 students by average grade
    """

    stmt = select(Students.fullname, func.round(func.avg(Grades.grade), 2).label('avggrade')).join(Grades).group_by(Students.id).order_by(desc('avggrade')).limit(5)
    rows = session.execute(stmt).fetchall()
    return rows

def select_students_with_top_grade_in_subject(subject_id: int):
    """
    Query student with the highest average grade in subject
    :param subject_id: subject id
    :return: rows student with the highest average grade in subject
    """
    stmt = select(Students.fullname, func.round(func.avg(Grades.grade), 2).label('avg_grade')).join(Grades).where(Grades.subject_id == subject_id).group_by(Students.id).order_by(desc('avg_grade')).limit(1)
    rows = session.execute(stmt).fetchall()
    return rows


def select_average_grade_in_subject_by_group(subject_id: int):
    """
    Query average grade in subject by group
    :param subject_id: subject id
    :return: rows average grade in subject
    """
    stmt = select(Subjects.name, Groups.name, func.round(func.avg(Grades.grade), 2).label('avg_grade')).join(Grades).join(Students).join(Groups).where(Grades.subject_id == subject_id).group_by(Subjects.id, Groups.id).order_by(desc('avg_grade'))
    rows = session.execute(stmt).fetchall()
    return rows

def select_average_grade():
    """
    Query average grade overall
    :return: rows average grade
    """
    stmt = select(func.round(func.avg(Grades.grade), 2).label('avg_grade'))
    rows = session.execute(stmt).fetchall()
    return rows

def select_subject_by_teacher(teacher_id: int):
    """
    Query subject by teacher
    :param teacher_id: teacher id
    :return: rows subject by teacher
    """
    stmt = select(Subjects.name, Teachers.fullname).join(Teachers).where(Teachers.id == teacher_id).group_by(Subjects.name, Teachers.fullname)
    rows = session.execute(stmt).fetchall()
    return rows

def select_students_from_group(group_id: int):
    """
    Query students from group
    :param group_id: group id
    :return: rows students from group
    """
    stmt = select(Students.fullname).join(Groups).where(Groups.id == group_id)
    rows = session.execute(stmt).fetchall()
    return rows


def select_students_from_group_by_subject(group_id: int, subject_id: int):
    """
    Query students from group by subject
    :param group_id: group id
    :param subject_id: subject id
    :return: rows students from group by subject
    """
    stmt = select(Students.fullname, Grades.grade, Grades.student_id, Grades.date).join(Groups).join(Grades).where(Groups.id == group_id, Grades.subject_id == subject_id)
    rows = session.execute(stmt).fetchall()
    return rows

def select_average_grade_from_subject_by_teacher(teacher_id: int, subject_id: int):
    """
    Query average grade from subject by teacher
    :param teacher_id: teacher id
    :param subject_id: subject id
    :return: rows average grade from subject by teacher
    """
    stmt = select(func.round(func.avg(Grades.grade), 2).label('avg_grade'), Teachers.fullname).select_from(Grades).join(Subjects, Subjects.id == Grades.subject_id).join(Teachers, Teachers.id == Subjects.teacher_id).where(Teachers.id == teacher_id, Subjects.id == subject_id).group_by(Teachers.fullname)
    rows = session.execute(stmt).fetchall()
    return rows


def select_subjects_by_student(student_email: str):
    """
    Query subjects by student
    :param student_email: student email
    :return: rows subject by student
    """
    stmt = select(Students.fullname, Subjects.name).join(Groups, Groups.id == Students.group_id).join(Subjects, Subjects.group_id == Groups.id).where(Students.email == student_email).group_by(Students.fullname, Subjects.name)
    rows = session.execute(stmt).fetchall()
    return rows

def select_subjects_by_student_from_teacher(teacher_id: int, student_id: str):
    """
    Query subjects by student from teacher
    :param teacher_id: teacher id
    :param student_id: student id
    :return: rows subjects by student from teacher
    """
    stmt = select(Students.fullname, Subjects.name).join(Groups, Groups.id == Students.group_id).join(Subjects, Subjects.group_id == Groups.id).join(Teachers, Teachers.id == Subjects.teacher_id).where(Teachers.id == teacher_id, Students.id == student_id).group_by(Students.fullname, Subjects.name)
    rows = session.execute(stmt).fetchall()
    return rows


# --- additional queries ---

def select_average_grade_from_subject_by_student_form_teacher(teacher_id: int, student_id: int):
    """
    Query average grade from subject by student from teacher
    :param teacher_id: teacher id
    :param student_id: student id
    :return: rows average grade from subject by student from teacher
    """
    stmt = select(func.round(func.avg(Grades.grade), 2).label('avg_grade'), Students.fullname.label('studentname'), Teachers.fullname.label('teachername')).select_from(Grades).join(Subjects, Subjects.id == Grades.subject_id).join(Teachers, Teachers.id == Subjects.teacher_id).join(Students, Students.id == Grades.student_id).where(Teachers.id == teacher_id, Students.id == student_id).group_by(Teachers.fullname, Students.fullname)
    rows = session.execute(stmt).fetchall()
    return rows


def select_grades_from_group_by_subject_on_last_class(group_id: int, subject_id: int):
    """
    Query grades of students in a group for a subject on the last class
    :param group_id: group id
    :param subject_id: subject id
    :return: rows grades from group by subject on last class
    """
    last_date = select(func.max(Grades.date)).select_from(Grades).join(Students, Students.id == Grades.student_id).where(Students.group_id == group_id, Grades.subject_id == subject_id).scalar_subquery()
    stmt = select(Students.fullname, Grades.grade, Grades.date).select_from(Grades).join(Students, Students.id == Grades.student_id).where(Students.group_id == group_id, Grades.subject_id == subject_id, Grades.date == last_date)
    rows = session.execute(stmt).fetchall()
    return rows

if __name__ == "__main__":
    # print("top 5 students by average grade:")
    # top_5_students_by_average_grade = select_top_5_students_by_average_grade()
    # print(top_5_students_by_average_grade)
    # print("student with the highest average grade in subject:")
    # students_with_top_grade_in_subject = select_students_with_top_grade_in_subject(subject_id=2)
    # print(students_with_top_grade_in_subject)
    # print("average grade in subject by group:")
    # average_grade_in_subject_by_group = select_average_grade_in_subject_by_group(subject_id=2)
    # print(average_grade_in_subject_by_group)
    print("average grade:")
    average_grade = select_average_grade()
    print(average_grade)
    # print("subject by teacher:")
    # subject_by_teacher = select_subject_by_teacher(1)
    # print(subject_by_teacher)
    # print("students from group:")
    # students_from_group = select_students_from_group(2)
    # print(students_from_group)
    # print("students from group by subject:")
    # students_from_group_by_subject = select_students_from_group_by_subject(1, 1)
    # print(students_from_group_by_subject)
    # print("average grade from subject by teacher:")
    # average_grade_from_subject_by_teacher = select_average_grade_from_subject_by_teacher(1, 1)
    # print(average_grade_from_subject_by_teacher)
    # print("subjects by student:")
    # subjects_by_student = select_subjects_by_student("uhernandez@example.net")
    # print(subjects_by_student)
    # print("subjects by student from teacher:")
    # subjects_by_student_from_teacher = select_subjects_by_student_from_teacher(1, 1)
    # print(subjects_by_student_from_teacher)

    # print("average grade from subject by student from teacher:")
    # average_grade_from_subject_by_student_from_teacher = select_average_grade_from_subject_by_student_form_teacher(1, 1)
    # print(average_grade_from_subject_by_student_from_teacher)
    # print("grades from group by subject on last class:")
    # grades_from_group_by_subject_on_last_class = select_grades_from_group_by_subject_on_last_class(1, 1)
    # print(grades_from_group_by_subject_on_last_class)
