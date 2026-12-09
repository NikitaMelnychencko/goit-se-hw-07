from datetime import date as date_

from sqlalchemy import Date, ForeignKey, Integer, String, Text, and_, create_engine, desc, func, select
from sqlalchemy.orm import Mapped, declarative_base, mapped_column, relationship, sessionmaker

engine = create_engine('sqlite:///school.db', echo=False)
DBSession = sessionmaker(bind=engine)
session = DBSession()

Base = declarative_base()



class Students(Base):
    __tablename__ = 'students'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    fullname: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    group_id: Mapped[int] = mapped_column(Integer, ForeignKey('groups.id'))
    grades: Mapped[list['Grades']] = relationship('Grades', back_populates='student')
    group: Mapped['Groups'] = relationship('Groups', back_populates='students')


class Groups(Base):
    __tablename__ = 'groups'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    students: Mapped[list['Students']] = relationship('Students', back_populates='group')
    subjects: Mapped[list['Subjects']] = relationship('Subjects', back_populates='group')

class Teachers(Base):
    __tablename__ = 'teachers'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    fullname: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    grades: Mapped[list["Grades"]] = relationship(
        "Grades",
        secondary="subjects",
        primaryjoin="Teachers.id == Subjects.teacher_id",
        secondaryjoin="Subjects.id == Grades.subject_id",
        viewonly=True,
        back_populates="teacher",
    )
    subjects: Mapped[list['Subjects']] = relationship('Subjects', back_populates='teacher')

class Subjects(Base):
    __tablename__ = 'subjects'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    teacher_id: Mapped[int] = mapped_column(Integer, ForeignKey('teachers.id'))
    group_id: Mapped[int] = mapped_column(Integer, ForeignKey('groups.id'))
    grades: Mapped[list['Grades']] = relationship('Grades', back_populates='subject')
    teacher: Mapped['Teachers'] = relationship('Teachers', back_populates='subjects')
    group: Mapped['Groups'] = relationship('Groups', back_populates='subjects')


class Grades(Base):
    __tablename__ = 'grades'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey('students.id'))
    subject_id: Mapped[int] = mapped_column(Integer, ForeignKey('subjects.id'))
    grade: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[date_] = mapped_column(Date, nullable=False)
    student: Mapped['Students'] = relationship('Students', back_populates='grades')
    subject: Mapped['Subjects'] = relationship('Subjects', back_populates='grades')
    teacher: Mapped["Teachers"] = relationship(
        "Teachers",
        secondary="subjects",
        primaryjoin="Grades.subject_id == Subjects.id",
        secondaryjoin="Subjects.teacher_id == Teachers.id",
        viewonly=True,
        back_populates="grades",
    )

Base.metadata.create_all(engine)
Base.metadata.bind = engine

if __name__ == "__main__":
    pass
