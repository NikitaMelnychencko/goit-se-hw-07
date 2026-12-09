from sqlalchemy import create_engine, Integer, String, ForeignKey, select, Text, and_, desc, func
from sqlalchemy.orm import declarative_base, sessionmaker, Mapped, mapped_column, relationship
from create_db import Students, session, Groups, Teachers, Subjects, Grades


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
    Query students with top grade in subject
    :param subject_id: subject id
    :return: rows students with top grade in subject
    """
    stmt = select(Students.fullname, Grades.grade).join(Grades).where(Grades.subject_id == subject_id).order_by(desc(Grades.grade)).limit(1)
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
    try:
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
    rows = None
    try:
    stmt = select(Students.fullname, Grades.grade, Grades.student_id, Grades.date).join(Groups).join(Grades).where(Groups.id == group_id, Grades.subject_id == subject_id)
    rows = session.execute(stmt).fetchall()
    return rows

def select_average_grade_from_subject_by_teacher(cur: sqlite3.Cursor, teacher_id: int, subject_id: int):
    """
    Query average grade from subject by teacher
    :param cur: the Connection object
    :param teacher_id: teacher id
    :return: rows average grade from subject by teacher
    """
    rows = None
    try:
        cur.execute("""SELECT AVG(g.grade)as avg_grade, t.fullname  FROM grades as g
                        LEFT JOIN subjects as s ON s.id = g.subject_id
                        LEFT JOIN teachers as t ON t.id = s.teacher_id
                        WHERE t.id = ? AND s.id = ?""", (teacher_id, subject_id))
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(e)
    finally:
        cur.close()
    return rows


def select_subjects_by_student(cur: sqlite3.Cursor, student_email: str):
    """
    Query subjects by student
    :param cur: the Connection object
    :param student_id: student id
    :return: rows subject by student
    """
    rows = None
    try:
        cur.execute("""SELECT s.fullname, sub.name FROM students as s
                        LEFT JOIN groups AS g ON g.id = s.group_id
                        LEFT JOIN subjects AS sub ON sub.group_id = g.id
                        WHERE s.email = ?
                        GROUP BY s.fullname, sub.name;""", (student_email,))
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(e)
    finally:
        cur.close()
    return rows

def select_subjects_by_student_from_teacher(cur: sqlite3.Cursor, teacher_id: int, student_id: str):
    """
    Query subjects by student from teacher
    :param cur: the Connection object
    :param teacher_email: teacher id
    :param student_email: student id
    :return: rows subjects by student from teacher
    """
    rows = None
    try:
        cur.execute("""SELECT s.fullname, sub.name FROM students as s
                        LEFT JOIN groups AS g ON g.id = s.group_id
                        LEFT JOIN subjects AS sub ON sub.group_id = g.id
                        LEFT JOIN teachers AS t ON t.id = sub.teacher_id
                        WHERE t.id = ? AND s.id = ?
                        GROUP BY s.fullname, sub.name;""", (teacher_id, student_id))
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(e)
    finally:
        cur.close()
    return rows


# --- additional queries ---

def select_average_grade_from_subject_by_student_form_teacher(cur: sqlite3.Cursor, teacher_id: int, student_id: int):
    """
    Query average grade from subject by student from teacher
    :param cur: the Connection object
    :param teacher_id: teacher id
    :param student_id: student id
    :return: rows average grade from subject by student from teacher
    """
    rows = None
    try:
        cur.execute("""SELECT AVG(g.grade)as avg_grade, s.fullname as studentname, t.fullname as teachername  FROM grades as g
                        LEFT JOIN subjects as sub ON sub.id = g.subject_id
                        LEFT JOIN teachers as t ON t.id = sub.teacher_id
                        LEFT JOIN students as s ON s.id = g.student_id
                        WHERE t.id = ? AND s.id = ?
                        GROUP BY t.fullname, s.fullname;""", (teacher_id, student_id))
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(e)
    finally:
        cur.close()
    return rows


def select_grades_from_group_by_subject_on_last_class(cur: sqlite3.Cursor, group_id: int, subject_id: int):
    """
    Query grades of students in a group for a subject on the last class
    :param cur: the Connection object
    :param group_id: group id
    :param subject_id: subject id
    :return: rows grades from group by subject on last class
    """
    rows = None
    try:
        cur.execute("""SELECT s.fullname, g.grade, g.date
                        FROM grades AS g
                        JOIN students AS s ON s.id = g.student_id
                        WHERE s.group_id = ?
                          AND g.subject_id = ?
                          AND g.date = (
                              SELECT MAX(g2.date)
                              FROM grades AS g2
                              JOIN students AS s2 ON s2.id = g2.student_id
                              WHERE s2.group_id = ?
                                AND g2.subject_id = ?
                          );""", (group_id, subject_id, group_id, subject_id))
        rows = cur.fetchall()
    except sqlite3.Error as e:
        print(e)
    finally:
        cur.close()
    return rows

if __name__ == "__main__":
    # print("top 5 students by average grade:")
    # top_5_students_by_average_grade = select_top_5_students_by_average_grade()
    # print(top_5_students_by_average_grade)
    # print("students with top grade in subject:")
    # students_with_top_grade_in_subject = select_students_with_top_grade_in_subject(subject_id=2)
    # print(students_with_top_grade_in_subject)
    # print("average grade in subject by group:")
    # average_grade_in_subject_by_group = select_average_grade_in_subject_by_group(subject_id=2)
    # print(average_grade_in_subject_by_group)
    print("average grade:")
    average_grade = select_average_grade()
    print(average_grade)
    # print("subject by teacher:")
    # subject_by_teacher = select_subject_by_teacher(cur, 1)
    # print(subject_by_teacher)
    # print("students from group:")
    # students_from_group = select_students_from_group(cur, 2)
    # print(students_from_group)
    # print("students from group by subject:")
    # students_from_group_by_subject = select_students_from_group_by_subject(cur, 1, 1)
    # print(students_from_group_by_subject)
    # print("average grade from subject by teacher:")
    # average_grade_from_subject_by_teacher = select_average_grade_from_subject_by_teacher(cur, 1, 1)
    # print(average_grade_from_subject_by_teacher)
    # print("subject by student:")
    # subject_by_student = select_subject_by_student(cur, 1)
    # print(subject_by_student)
    # print("subjects by student:")
    # subjects_by_student = select_subjects_by_student(cur, "uhernandez@example.net")
    # print(subjects_by_student)
    # print("subjects by student from teacher:")
    # subjects_by_student_from_teacher = select_subjects_by_student_from_teacher(cur, 1, 1)
    # print(subjects_by_student_from_teacher)

    # print("average grade from subject by student from teacher:")
    # average_grade_from_subject_by_student_from_teacher = select_average_grade_from_subject_by_student_form_teacher(cur, 1, 1)
    # print(average_grade_from_subject_by_student_from_teacher)
    # print("grades from group by subject on last class:")
    # grades_from_group_by_subject_on_last_class = select_grades_from_group_by_subject_on_last_class(cur, 1, 1)
    # print(grades_from_group_by_subject_on_last_class)