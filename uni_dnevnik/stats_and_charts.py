import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

BLUE = "#3f7fa8"
GREY = "#b9c4cc"


def discipline_table(discipline):
    rows = []
    for s in discipline.students:
        rows.append({
            "Фак. номер": s.number,
            "Име": s.name,
            "Среден от оценки": discipline.average(s),
            "Отсъствия": discipline.absence_hours(s),
            "Заверка": "да" if discipline.has_approval(s) else "не",
            "Крайна оценка": discipline.final_grade(s),
        })
    table = pd.DataFrame(rows)
    for column in ("Среден от оценки", "Крайна оценка"):
        table[column] = pd.to_numeric(table[column])
    return table


def export_csv(discipline, path):
    discipline_table(discipline).to_csv(path, index=False, sep=";", decimal=",",
                                        encoding="utf-8-sig")


def grade_stats(discipline):
    values = np.array([g.value for g in discipline.grades])
    if values.size == 0:
        return {}
    return {
        "Брой": values.size,
        "Средно": round(float(np.mean(values)), 2),
        "Медиана": round(float(np.median(values)), 2),
        "Отклонение": round(float(np.std(values)), 2),
        "Слаби": int(np.sum(values < 3)),
    }


def kind_averages(discipline):
    table = pd.DataFrame([g.to_dict() for g in discipline.grades])
    return table.groupby("kind")["value"].mean().round(2)


def discipline_figure(discipline):
    figure = Figure(figsize=(8.5, 3.6), layout="constrained")
    left, right = figure.subplots(1, 2)

    rounded = [2 if g.value < 3 else int(g.value + 0.5) for g in discipline.grades]
    sns.countplot(x=rounded, order=[2, 3, 4, 5, 6], color=BLUE, ax=left)
    left.set(title="Разпределение на оценките", xlabel="Оценка", ylabel="Брой")

    table = discipline_table(discipline).dropna(subset=["Среден от оценки"])
    sns.scatterplot(data=table, x="Отсъствия", y="Среден от оценки",
                    color=BLUE, s=50, ax=right)
    right.set(title="Отсъствия и успех", xlabel="Отсъствия (часове)",
              ylabel="Среден от оценки", ylim=(1.8, 6.2))
    return figure


def student_figure(student, disciplines):
    rows = []
    for d in disciplines:
        mine = d.average(student)
        if mine is None:
            continue
        group = np.mean([g.value for g in d.grades])
        for who, value in zip(("Аз", "Групата"), (mine, group)):
            rows.append({"Дисциплина": d.name, "Кой": who, "Среден": value})

    figure = Figure(figsize=(8.5, 3.8), layout="constrained")
    ax = figure.subplots()
    if not rows:
        ax.text(0.5, 0.5, "Още няма оценки", ha="center")
        ax.axis("off")
        return figure
    sns.barplot(data=pd.DataFrame(rows), x="Среден", y="Дисциплина", hue="Кой",
                palette={"Аз": BLUE, "Групата": GREY}, ax=ax)
    ax.set(title="Моите оценки спрямо групата", xlabel="Среден от оценки",
           ylabel="", xlim=(2, 6))
    ax.legend(title="", loc="upper left", bbox_to_anchor=(1, 1))
    return figure
