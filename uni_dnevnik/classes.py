import hashlib

import numpy as np

from helpers import DnevnikError, InvalidGradeError

EXAM = "Изпит"
GRADE_KINDS = ("Контролна", "Курсова работа", EXAM)

LATE, UNEXCUSED, EXCUSED = "Закъснение", "Неуважено", "Уважено"
ABSENCE_HOURS = {LATE: 0.5, UNEXCUSED: 1, EXCUSED: 0}
MAX_ABSENCES = 4

FEEDBACK_KINDS = ("Похвала", "Забележка")

CURRENT_WEIGHT = 0.4
EXAM_WEIGHT = 0.6


class GradeValue:
    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, owner):
        if obj is None:
            return self
        return getattr(obj, self.name)

    def __set__(self, obj, value):
        try:
            number = float(str(value).replace(",", "."))
        except ValueError:
            raise InvalidGradeError("Оценката трябва да е число")
        if not 2 <= number <= 6:
            raise InvalidGradeError("Оценката трябва да е между 2 и 6")
        setattr(obj, self.name, round(number, 2))


class Text:
    def __init__(self, label):
        self.label = label

    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, owner):
        if obj is None:
            return self
        return getattr(obj, self.name)

    def __set__(self, obj, value):
        value = value.strip()
        if not value:
            raise DnevnikError(f"Полето „{self.label}“ е празно")
        setattr(obj, self.name, value)


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class Person:
    username = Text("Фак. номер / потребител")
    name = Text("Име")

    def __init__(self, username, name, password_hash):
        self.username = username
        self.name = name
        self.__password = password_hash

    def check_password(self, password):
        return self.__password == hash_password(password)

    def change_password(self, old, new):
        if not self.check_password(old):
            raise DnevnikError("Старата парола е грешна")
        if len(new) < 4:
            raise DnevnikError("Новата парола трябва да е поне 4 символа")
        self.__password = hash_password(new)

    def role(self):
        raise NotImplementedError

    def to_dict(self):
        return {"username": self.username, "name": self.name,
                "password": self.__password}

    def __str__(self):
        return f"{self.name} ({self.role()})"

    def __eq__(self, other):
        return isinstance(other, Person) and self.username == other.username

    def __hash__(self):
        return hash(self.username)

    def __lt__(self, other):
        return self.name < other.name


class Student(Person):
    def __init__(self, number, name, password_hash, program):
        super().__init__(number, name, password_hash)
        if not self.username.isdigit():
            raise DnevnikError("Факултетният номер трябва да е само от цифри")
        self.program = program

    @property
    def number(self):
        return self.username

    def role(self):
        return "студент"

    def to_dict(self):
        data = super().to_dict()
        data["program"] = self.program
        return data


class Teacher(Person):
    def __init__(self, username, name, password_hash, title):
        super().__init__(username, name, password_hash)
        self.title = title

    def role(self):
        return "преподавател"

    def to_dict(self):
        data = super().to_dict()
        data["title"] = self.title
        return data

    def __str__(self):
        return f"{self.title} {super().__str__()}"


class Record:
    def __init__(self, number, kind, day):
        self.number = number
        self.kind = kind
        self.day = day

    def to_dict(self):
        return {"number": self.number, "kind": self.kind, "day": self.day}

    def info(self):
        raise NotImplementedError


class Grade(Record):
    value = GradeValue()

    def __init__(self, number, kind, day, value):
        super().__init__(number, kind, day)
        self.value = value

    def to_dict(self):
        return {**super().to_dict(), "value": self.value}

    def info(self):
        return f"{self.value:.2f}"


class Absence(Record):
    @property
    def hours(self):
        return ABSENCE_HOURS[self.kind]

    def info(self):
        return f"{self.hours} ч."


class Feedback(Record):
    text = Text("Отзив")

    def __init__(self, number, kind, day, text):
        super().__init__(number, kind, day)
        self.text = text

    def to_dict(self):
        return {**super().to_dict(), "text": self.text}

    def info(self):
        return self.text


class Discipline:
    def __init__(self, code, name, credits, semester, teacher):
        self.code = code
        self.name = name
        self.credits = credits
        self.semester = semester
        self.teacher = teacher
        self.students = []
        self.grades = []
        self.absences = []
        self.feedback = []

    def __str__(self):
        return f"{self.name} ({self.semester} сем.)"

    def __len__(self):
        return len(self.students)

    def __contains__(self, student):
        return student in self.students

    def enroll(self, student):
        if student in self:
            raise DnevnikError(f"{student.name} вече е записан в дисциплината")
        self.students.append(student)
        self.students.sort()

    def grades_of(self, student, kind=None):
        for grade in self.grades:
            if grade.number != student.number:
                continue
            if kind is None or grade.kind == kind:
                yield grade

    def absences_of(self, student):
        return list(filter(lambda a: a.number == student.number, self.absences))

    def feedback_of(self, student):
        return list(filter(lambda f: f.number == student.number, self.feedback))

    def absence_hours(self, student):
        return sum(map(lambda a: a.hours, self.absences_of(student)))

    def has_approval(self, student):
        return self.absence_hours(student) <= MAX_ABSENCES

    def average(self, student):
        values = [g.value for g in self.grades_of(student)]
        return round(float(np.mean(values)), 2) if values else None

    def final_grade(self, student):
        exams = sorted(self.grades_of(student, EXAM), key=lambda g: g.day)
        if not exams:
            return None
        exam = exams[-1].value
        if exam < 3:
            return 2.0
        current = [g.value for g in self.grades_of(student) if g.kind != EXAM]
        if not current:
            return exam
        result = np.average([np.mean(current), exam],
                            weights=[CURRENT_WEIGHT, EXAM_WEIGHT])
        return round(float(result), 2)
