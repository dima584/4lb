"""Application service for doctors' continuing professional development."""

from datetime import datetime

from .models import (
    Course,
    CourseCompletion,
    Doctor,
    QualificationRuleError,
    subtract_calendar_years,
)


REQUIRED_POINTS = 50
PERIOD_YEARS = 5


class QualificationRegister:
    """Store course completions and calculate each doctor's five-year total."""

    def __init__(self) -> None:
        self._completions: list[CourseCompletion] = []
        self._next_completion_id = 1

    @property
    def completions(self) -> tuple[CourseCompletion, ...]:
        """Return an immutable view of all registered completions."""
        return tuple(self._completions)

    def record_completion(
        self, doctor: Doctor, course: Course, completed_at: datetime
    ) -> CourseCompletion:
        """Register a doctor's successful completion of a course."""
        if not isinstance(doctor, Doctor):
            raise QualificationRuleError("Потрібно передати об'єкт Doctor.")
        if not isinstance(course, Course):
            raise QualificationRuleError("Потрібно передати об'єкт Course.")
        if not isinstance(completed_at, datetime):
            raise QualificationRuleError("Дата проходження курсу має бути datetime.")

        completion = CourseCompletion(
            completion_id=self._next_completion_id,
            doctor=doctor,
            course=course,
            completed_at=completed_at,
        )
        self._completions.append(completion)
        self._next_completion_id += 1
        return completion

    def points_for_last_five_years(self, doctor: Doctor, as_of: datetime) -> int:
        """Sum points in the inclusive calendar interval [as_of - 5 years, as_of]."""
        if not isinstance(doctor, Doctor):
            raise QualificationRuleError("Потрібно передати об'єкт Doctor.")
        if not isinstance(as_of, datetime):
            raise QualificationRuleError("Контрольна дата має бути datetime.")

        period_start = subtract_calendar_years(as_of, PERIOD_YEARS)
        total = 0
        for completion in self._completions:
            if completion.doctor.doctor_id != doctor.doctor_id:
                continue
            # Reject ambiguous comparison of timezone-aware and naive timestamps.
            if (completion.completed_at.tzinfo is None) != (as_of.tzinfo is None):
                raise QualificationRuleError(
                    "Дата проходження і контрольна дата мають однаковий тип часового поясу."
                )
            if period_start <= completion.completed_at <= as_of:
                total += completion.course.points
        return total

    def doctors_below_requirement(
        self, doctors: list[Doctor] | tuple[Doctor, ...], as_of: datetime
    ) -> list[tuple[Doctor, int, int]]:
        """Return (doctor, earned_points, missing_points) for doctors below 50 points."""
        if not isinstance(as_of, datetime):
            raise QualificationRuleError("Контрольна дата має бути datetime.")
        result: list[tuple[Doctor, int, int]] = []
        seen_ids: set[str] = set()
        for doctor in doctors:
            if not isinstance(doctor, Doctor):
                raise QualificationRuleError("Список може містити лише об'єкти Doctor.")
            if doctor.doctor_id in seen_ids:
                continue
            seen_ids.add(doctor.doctor_id)
            points = self.points_for_last_five_years(doctor, as_of)
            if points < REQUIRED_POINTS:
                result.append((doctor, points, REQUIRED_POINTS - points))
        return result

    def ensure_requirement_met(self, doctor: Doctor, as_of: datetime) -> int:
        """Validate the five-year requirement or raise a domain-specific exception."""
        points = self.points_for_last_five_years(doctor, as_of)
        if points < REQUIRED_POINTS:
            missing = REQUIRED_POINTS - points
            raise QualificationRuleError(
                f"Лікар {doctor.full_name} має {points} із {REQUIRED_POINTS} балів; "
                f"бракує {missing} балів за останні {PERIOD_YEARS} років."
            )
        return points
