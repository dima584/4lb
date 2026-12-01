"""Unit tests for variant 10: doctors' continuing professional development."""

from datetime import datetime

import pytest

from qualification import (
    Course,
    Doctor,
    QualificationRegister,
    QualificationRuleError,
)


@pytest.fixture
def doctor() -> Doctor:
    return Doctor("D-001", "Коваль Олена Петрівна", "терапевт")


@pytest.fixture
def register() -> QualificationRegister:
    return QualificationRegister()


def test_record_course_completion(register, doctor):
    course = Course("C-001", "Доказова медицина", 20)
    completed_at = datetime(2026, 10, 10, 12, 0)

    completion = register.record_completion(doctor, course, completed_at)

    assert completion.completion_id == 1
    assert completion.doctor == doctor
    assert completion.course == course
    assert completion.completed_at == completed_at
    assert len(register.completions) == 1


def test_sum_points_for_last_five_years(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "Курс 1", 20), datetime(2023, 5, 1, 9, 0)
    )
    register.record_completion(
        doctor, Course("C-002", "Курс 2", 15), datetime(2025, 2, 1, 9, 0)
    )
    register.record_completion(
        doctor, Course("C-003", "Курс 3", 10), datetime(2026, 3, 1, 9, 0)
    )

    total = register.points_for_last_five_years(
        doctor, datetime(2026, 11, 29, 17, 0)
    )

    assert total == 45


def test_list_doctors_below_requirement(register, doctor):
    another_doctor = Doctor("D-002", "Мельник Андрій Іванович", "кардіолог")
    register.record_completion(
        doctor, Course("C-001", "Курс 1", 50), datetime(2025, 1, 1, 9, 0)
    )
    register.record_completion(
        another_doctor, Course("C-002", "Курс 2", 30), datetime(2025, 1, 1, 9, 0)
    )

    result = register.doctors_below_requirement(
        [doctor, another_doctor], datetime(2026, 11, 29, 17, 0)
    )

    assert len(result) == 1
    assert result[0] == (another_doctor, 30, 20)


def test_requirement_violation_raises_specific_exception(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "Курс 1", 35), datetime(2025, 6, 1, 9, 0)
    )

    with pytest.raises(QualificationRuleError, match="бракує 15 балів"):
        register.ensure_requirement_met(doctor, datetime(2026, 11, 29, 17, 0))


def test_exactly_50_points_meets_requirement(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "Курс 1", 30), datetime(2024, 6, 1, 9, 0)
    )
    register.record_completion(
        doctor, Course("C-002", "Курс 2", 20), datetime(2026, 6, 1, 9, 0)
    )

    total = register.ensure_requirement_met(doctor, datetime(2026, 11, 29, 17, 0))

    assert total == 50


def test_completion_on_five_year_cutoff_is_included(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "На межі періоду", 12), datetime(2021, 11, 29, 17, 0)
    )

    total = register.points_for_last_five_years(
        doctor, datetime(2026, 11, 29, 17, 0)
    )

    assert total == 12


def test_completion_before_five_year_cutoff_is_excluded(register, doctor):
    register.record_completion(
        doctor,
        Course("C-001", "Поза періодом", 40),
        datetime(2021, 11, 29, 16, 59, 59),
    )

    total = register.points_for_last_five_years(
        doctor, datetime(2026, 11, 29, 17, 0)
    )

    assert total == 0


def test_future_completion_is_not_counted(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "Майбутній курс", 50), datetime(2026, 12, 1, 9, 0)
    )

    total = register.points_for_last_five_years(
        doctor, datetime(2026, 11, 29, 17, 0)
    )

    assert total == 0


def test_course_requires_positive_integer_points():
    with pytest.raises(QualificationRuleError, match="додатним цілим"):
        Course("C-001", "Некоректний курс", 0)


def test_leap_day_cutoff_maps_to_february_28(register, doctor):
    register.record_completion(
        doctor, Course("C-001", "На початку періоду", 7), datetime(2019, 2, 28, 12, 0)
    )
    register.record_completion(
        doctor, Course("C-002", "До початку періоду", 11), datetime(2019, 2, 28, 11, 59, 59)
    )

    total = register.points_for_last_five_years(doctor, datetime(2024, 2, 29, 12, 0))

    assert total == 7
