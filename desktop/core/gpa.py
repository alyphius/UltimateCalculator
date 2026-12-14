"""GPA / CGPA calculation with selectable grading scales."""
from .safe_eval import CalcError

SCALES = {
    "Ethiopia (4.0)": {"A+": 4.0, "A": 4.0, "A-": 3.75, "B+": 3.5, "B": 3.0, "B-": 2.75,
                       "C+": 2.5, "C": 2.0, "C-": 1.75, "D": 1.0, "F": 0.0},
    "US (4.0)": {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7, "C+": 2.3,
                 "C": 2.0, "C-": 1.7, "D+": 1.3, "D": 1.0, "D-": 0.7, "F": 0.0},
}


def semester_gpa(courses, scale):
    """courses: list of (credit_hours, grade_letter). Returns (gpa, credits, points)."""
    table = SCALES[scale]
    credits = points = 0.0
    for cr, grade in courses:
        if cr <= 0:
            raise CalcError("Credit hours must be greater than 0")
        if grade not in table:
            raise CalcError(f"Grade '{grade}' is not in the {scale} scale")
        credits += cr
        points += cr * table[grade]
    if credits == 0:
        raise CalcError("Add at least one course with credit hours")
    return points / credits, credits, points


def cumulative(prev_cgpa, prev_credits, sem_gpa, sem_credits):
    total = prev_credits + sem_credits
    return (prev_cgpa * prev_credits + sem_gpa * sem_credits) / total, total
