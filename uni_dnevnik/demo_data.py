import random

from classes import (EXAM, EXCUSED, LATE, UNEXCUSED, Absence, Discipline, Feedback,
                    Grade, Student, Teacher, hash_password)
from university import University

TEACHERS = (
    ("ivanova", "Мария Иванова", "доц. д-р"),
    ("petrov", "Георги Петров", "гл. ас. д-р"),
)
STUDENTS = ("Александър Димов", "Борислав Колев", "Виктория Стоянова",
            "Габриела Маринова", "Даниел Тодоров", "Елена Христова",
            "Иван Георгиев", "Калина Попова", "Мартин Ангелов",
            "Николай Василев", "Радостина Илиева", "Стефан Михайлов")
DISCIPLINES = (
    ("DB", "Бази от данни", 6, 1, "petrov"),
    ("ST", "Приложна статистика", 5, 1, "ivanova"),
    ("PY", "Програмиране с Python", 6, 2, "ivanova"),
    ("ML", "Машинно обучение", 5, 2, "ivanova"),
    ("WT", "Уеб технологии", 5, 2, "petrov"),
)
SCHEDULE = (
    ("Понеделник", "17:30", "PY", "Лекция", "зала 204"),
    ("Вторник", "18:15", "WT", "Лекция", "зала 310"),
    ("Сряда", "17:30", "PY", "Упражнение", "лаб. 12"),
    ("Сряда", "19:15", "ML", "Лекция", "зала 204"),
    ("Четвъртък", "17:30", "WT", "Упражнение", "лаб. 8"),
    ("Петък", "18:15", "ML", "Упражнение", "лаб. 12"),
)
FEEDBACK = (("Похвала", "Активно участие в упражнението"),
            ("Похвала", "Много добре представена задача"),
            ("Забележка", "Домашната работа не е предадена навреме"))


def random_grade(level):
    value = random.gauss(level, 0.4)
    return min(6, max(2, round(value * 4) / 4))


def create_demo():
    random.seed(33)
    uni = University()
    password = hash_password("1234")

    for username, name, title in TEACHERS:
        uni.teachers[username] = Teacher(username, name, password, title)

    students = []
    for i, name in enumerate(STUDENTS, start=1):
        students.append(Student(f"26010{i:02}", name, password, "Информатика"))
    uni.students.insert_sorted([(s.number, s) for s in students])

    levels = {s.number: random.uniform(3.4, 6) for s in students}

    for code, name, credits, semester, teacher in DISCIPLINES:
        d = Discipline(code, name, credits, semester, uni.teachers[teacher])
        months = ("2026-03", "2026-04") if semester == 1 else ("2026-10", "2026-11")
        for s in students:
            d.enroll(s)
            level = levels[s.number]
            for _ in range(random.choice((0, 0, 1, 2, 3, 6))):
                kind = random.choice((LATE, UNEXCUSED, UNEXCUSED, EXCUSED))
                day = f"{random.choice(months)}-{random.randint(10, 28)}"
                d.absences.append(Absence(s.number, kind, day))
            for month in months:
                day = f"{month}-{random.randint(10, 28)}"
                d.grades.append(Grade(s.number, "Контролна", day,
                                      random_grade(level)))
            if semester == 1:
                d.grades.append(Grade(s.number, "Курсова работа", "2026-05-28",
                                      random_grade(level)))
                if d.has_approval(s):
                    d.grades.append(Grade(s.number, EXAM, "2026-06-18",
                                          random_grade(level)))
        for s in random.sample(students, 4):
            kind, text = random.choice(FEEDBACK)
            d.feedback.append(Feedback(s.number, kind, f"{months[-1]}-20", text))
        uni.disciplines[code] = d

    for day, time, code, kind, room in SCHEDULE:
        uni.schedule.append({"day": day, "time": time, "code": code,
                             "kind": kind, "room": room})
    return uni
