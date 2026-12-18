import json
from functools import reduce

from classes import (EXCUSED, Absence, Discipline, Feedback, Grade, Student,
                    Teacher, hash_password)
from binary_tree import BinaryTree, binary_search
from helpers import DnevnikError, LoginError, log_action

DATA_FILE = "data.json"
DAYS = ("Понеделник", "Вторник", "Сряда", "Четвъртък", "Петък")


class ScheduleIterator:
    def __init__(self, lessons):
        self.lessons = lessons
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.index >= len(DAYS):
            raise StopIteration
        day = DAYS[self.index]
        self.index += 1
        lessons = [x for x in self.lessons if x["day"] == day]
        return day, sorted(lessons, key=lambda x: x["time"])


class University:
    def __init__(self):
        self.teachers = {}
        self.students = BinaryTree()
        self.disciplines = {}
        self.schedule = []

    def save(self, path=DATA_FILE):
        data = {
            "teachers": [t.to_dict() for t in self.teachers.values()],
            "students": [s.to_dict() for s in self.students],
            "disciplines": [],
            "schedule": self.schedule,
        }
        for d in self.disciplines.values():
            data["disciplines"].append({
                "code": d.code, "name": d.name, "credits": d.credits,
                "semester": d.semester, "teacher": d.teacher.username,
                "students": [s.number for s in d.students],
                "grades": [g.to_dict() for g in d.grades],
                "absences": [a.to_dict() for a in d.absences],
                "feedback": [f.to_dict() for f in d.feedback],
            })
        text = json.dumps(data, ensure_ascii=False, indent=1)
        file = open(path, "w", encoding="utf-8")
        try:
            file.write(text)
        finally:
            file.close()

    @classmethod
    def load(cls, path=DATA_FILE):
        uni = cls()
        try:
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
            for t in data["teachers"]:
                uni.teachers[t["username"]] = Teacher(
                    t["username"], t["name"], t["password"], t["title"])
            students = [Student(s["username"], s["name"], s["password"], s["program"])
                        for s in data["students"]]
            uni.students.insert_sorted([(s.number, s) for s in students])
            for d in data["disciplines"]:
                disc = Discipline(d["code"], d["name"], d["credits"],
                                  d["semester"], uni.teachers[d["teacher"]])
                for number in d["students"]:
                    disc.enroll(uni.students.search(number))
                disc.grades = [Grade(**g) for g in d["grades"]]
                disc.absences = [Absence(**a) for a in d["absences"]]
                disc.feedback = [Feedback(**f) for f in d["feedback"]]
                uni.disciplines[disc.code] = disc
            uni.schedule = data["schedule"]
        except (ValueError, KeyError, TypeError, AttributeError):
            raise DnevnikError(f"Файлът {path} е повреден")
        return uni

    def login(self, username, password):
        person = self.teachers.get(username) or self.students.search(username)
        if person is None or not person.check_password(password):
            raise LoginError("Грешно потребителско име или парола")
        return person

    def disciplines_of(self, person):
        if isinstance(person, Teacher):
            return [d for d in self.disciplines.values() if d.teacher == person]
        return [d for d in self.disciplines.values() if person in d]

    def schedule_of(self, person):
        codes = {d.code for d in self.disciplines_of(person)}
        return ScheduleIterator([x for x in self.schedule if x["code"] in codes])

    def credits_of(self, student):
        passed = filter(lambda d: (d.final_grade(student) or 0) >= 3,
                        self.disciplines_of(student))
        return reduce(lambda total, d: total + d.credits, passed, 0)

    def success_of(self, student):
        points, credits = 0, 0
        for d in self.disciplines_of(student):
            final = d.final_grade(student)
            if final is None:
                continue
            points += final * d.credits
            credits += d.credits
        return round(points / credits, 2) if credits else None

    def excellent_students(self, students, limit=5.50):
        ranked = [(self.success_of(s), s) for s in students]
        ranked = sorted([x for x in ranked if x[0] is not None])
        start = binary_search([success for success, _ in ranked], limit)
        return [student for _, student in reversed(ranked[start:])]

    @log_action("добавена оценка")
    def add_grade(self, discipline, student, kind, day, value):
        discipline.grades.append(Grade(student.number, kind, day, value))
        self.save()

    @log_action("добавени отсъствия")
    def add_absences(self, discipline, students, kind, day):
        for student in students:
            discipline.absences.append(Absence(student.number, kind, day))
        self.save()

    @log_action("уважено отсъствие")
    def excuse_absence(self, absence):
        absence.kind = EXCUSED
        self.save()

    @log_action("добавен отзив")
    def add_feedback(self, discipline, student, kind, day, text):
        discipline.feedback.append(Feedback(student.number, kind, day, text))
        self.save()

    @log_action("изтрит запис")
    def delete_record(self, records, record):
        records.remove(record)
        self.save()

    @log_action("записан студент")
    def enroll(self, discipline, number, name, program):
        number = number.strip()
        student = self.students.search(number)
        if student is None:
            student = Student(number, name, hash_password(number), program)
        discipline.enroll(student)
        self.students.insert(number, student)
        self.save()
        return student

    @log_action("регистриран студент")
    def register(self, number, name, program, password):
        number = number.strip()
        if self.students.search(number) is not None:
            raise DnevnikError("Вече има студент с този факултетен номер")
        student = Student(number, name, hash_password(password), program)
        if len(password) < 4:
            raise DnevnikError("Паролата трябва да е поне 4 символа")
        student.program = program.strip() or "-"
        self.students.insert(number, student)
        self.save()
        return student

    @log_action("сменена парола")
    def change_password(self, person, old, new):
        person.change_password(old, new)
        self.save()
