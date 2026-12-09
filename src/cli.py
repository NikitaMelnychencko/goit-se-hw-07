import argparse
from datetime import date

from sqlalchemy.exc import IntegrityError

from models import Grades, Groups, Students, Subjects, Teachers, session

MODELS = {
    "Teacher": Teachers,
    "Teachers": Teachers,
    "Student": Students,
    "Students": Students,
    "Group": Groups,
    "Groups": Groups,
    "Subject": Subjects,
    "Subjects": Subjects,
    "Grade": Grades,
    "Grades": Grades,
}


def model_cls(name):
    cls = MODELS.get(name)
    if cls is None:
        known = ", ".join(sorted(set(MODELS)))
        raise SystemExit(f"Невідома модель: {name}. Доступні: {known}")
    return cls


def values(cls, args):
    columns = {c.name: c for c in cls.__table__.columns if c.name != "id"}
    raw = {
        "name": args.name,
        "fullname": args.fullname,
        "email": args.email,
        "group_id": args.group_id,
        "teacher_id": args.teacher_id,
        "student_id": args.student_id,
        "subject_id": args.subject_id,
        "grade": args.grade,
        "date": args.date,
    }
    if raw["name"] and "fullname" in columns and not raw["fullname"]:
        raw["fullname"] = raw["name"]
    data = {}
    for key in columns:
        value = raw.get(key)
        if value is None:
            continue
        if key == "date":
            try:
                value = date.fromisoformat(value)
            except ValueError:
                raise SystemExit("Дата має бути у форматі YYYY-MM-DD")
        data[key] = value
    return data


def show(obj):
    print(
        ", ".join(f"{c.name}={getattr(obj, c.name)}" for c in obj.__table__.columns)
    )


def create(cls, args):
    data = values(cls, args)

    missing = [
        c.name
        for c in cls.__table__.columns
        if c.name != "id" and not c.nullable and c.name not in data
    ]
    if missing:
        raise SystemExit(f"Для створення бракує: {', '.join(missing)}")
    obj = cls(**data)
    session.add(obj)
    session.commit()
    show(obj)


def list_rows(cls):
    rows = session.query(cls).all()
    if not rows:
        print("Порожньо")
        return
    for obj in rows:
        show(obj)


def update(cls, args):
    if args.id is None:
        raise SystemExit("Для update потрібен --id")
    obj = session.get(cls, args.id)
    if obj is None:
        raise SystemExit(f"Не знайдено {cls.__name__} id={args.id}")
    data = values(cls, args)
    if not data:
        raise SystemExit("Немає полів для оновлення")
    for key, value in data.items():
        setattr(obj, key, value)
    session.commit()
    show(obj)


def remove(cls, args):
    if args.id is None:
        raise SystemExit("Для remove потрібен --id")
    obj = session.get(cls, args.id)
    if obj is None:
        raise SystemExit(f"Не знайдено {cls.__name__} id={args.id}")
    session.delete(obj)
    session.commit()
    print(f"Видалено {cls.__name__} id={args.id}")


def main():
    parser = argparse.ArgumentParser(description="CRUD операції з базою школи")
    parser.add_argument(
        "-a", "--action", required=True, choices=["create", "list", "update", "remove"]
    )
    parser.add_argument("-m", "--model", required=True)
    parser.add_argument("--id", type=int)
    parser.add_argument("-n", "--name", help="name або fullname")
    parser.add_argument("--fullname")
    parser.add_argument("--email")
    parser.add_argument("--group_id", type=int)
    parser.add_argument("--teacher_id", type=int)
    parser.add_argument("--student_id", type=int)
    parser.add_argument("--subject_id", type=int)
    parser.add_argument("--grade", type=int)
    parser.add_argument("--date", help="YYYY-MM-DD")
    args = parser.parse_args()
    cls = model_cls(args.model)
    try:
        if args.action == "create":
            create(cls, args)
        elif args.action == "list":
            list_rows(cls)
        elif args.action == "update":
            update(cls, args)
        else:
            remove(cls, args)
    except IntegrityError as exc:
        session.rollback()
        raise SystemExit(f"Помилка бази: {exc.orig}") from exc


if __name__ == "__main__":
    main()
