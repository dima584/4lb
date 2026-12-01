"""Domain models for the continuing professional development register."""

from dataclasses import dataclass
from datetime import datetime


class QualificationRuleError(ValueError):
    """Raised when a continuing-education business rule is violated."""


@dataclass(frozen=True)
class Doctor:
    """A doctor whose professional-development points are tracked."""

    doctor_id: str
    full_name: str
    specialty: str

    def __post_init__(self) -> None:
        if not self.doctor_id.strip():
            raise QualificationRuleError("Ідентифікатор лікаря не може бути порожнім.")
        if not self.full_name.strip():
            raise QualificationRuleError("ПІБ лікаря не може бути порожнім.")
        if not self.specialty.strip():
            raise QualificationRuleError("Спеціальність лікаря не може бути порожньою.")


@dataclass(frozen=True)
class Course:
    """A professional-development course with an awarded point value."""

    course_id: str
    title: str
    points: int

    def __post_init__(self) -> None:
        if not self.course_id.strip():
            raise QualificationRuleError("Ідентифікатор курсу не може бути порожнім.")
        if not self.title.strip():
            raise QualificationRuleError("Назва курсу не може бути порожньою.")
        if type(self.points) is not int or self.points <= 0:
            raise QualificationRuleError("Кількість балів курсу має бути додатним цілим числом.")


@dataclass(frozen=True)
class CourseCompletion:
    """A completed course linked to one doctor and one course."""

    completion_id: int
    doctor: Doctor
    course: Course
    completed_at: datetime

    def __post_init__(self) -> None:
        if self.completion_id < 1:
            raise QualificationRuleError("Ідентифікатор проходження має бути додатним.")
        if not isinstance(self.completed_at, datetime):
            raise QualificationRuleError("Дата проходження курсу має бути datetime.")


def subtract_calendar_years(value: datetime, years: int) -> datetime:
    """Subtract whole calendar years, mapping 29 February to 28 February if needed."""
    try:
        return value.replace(year=value.year - years)
    except ValueError:
        # The only expected replace failure is 29 February in a non-leap year.
        return value.replace(year=value.year - years, day=28)
