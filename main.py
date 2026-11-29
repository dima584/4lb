"""Run the three use cases for variant 10 and demonstrate a rule violation."""

from datetime import datetime

from qualification import Course, Doctor, QualificationRegister, QualificationRuleError


def main() -> None:
    register = QualificationRegister()
    as_of = datetime(2026, 11, 29, 17, 0)

    doctor_qualified = Doctor("D-001", "Коваль Олена Петрівна", "терапевт")
    doctor_below = Doctor("D-002", "Мельник Андрій Іванович", "кардіолог")
    doctors = [doctor_qualified, doctor_below]

    # Existing course history for the selected doctors.
    register.record_completion(
        doctor_qualified,
        Course("C-001", "Основи доказової медицини", 20),
        datetime(2024, 4, 15, 12, 0),
    )
    register.record_completion(
        doctor_qualified,
        Course("C-002", "Комунікація з пацієнтом", 10),
        datetime(2025, 7, 10, 12, 0),
    )
    register.record_completion(
        doctor_below,
        Course("C-003", "Основи клінічної практики", 15),
        datetime(2024, 8, 20, 12, 0),
    )
    register.record_completion(
        doctor_below,
        Course("C-004", "Безпека пацієнта", 10),
        datetime(2026, 2, 5, 12, 0),
    )

    print("КОМП'ЮТЕРНИЙ ПРАКТИКУМ №4 — ПІДВИЩЕННЯ КВАЛІФІКАЦІЇ ЛІКАРІВ")
    print(f"Контрольна дата: {as_of:%d.%m.%Y}")

    # Use case 1: register a completed course for a doctor.
    print("\n1. Зарахувати лікарю курс")
    new_course = Course("C-005", "Невідкладні стани в медичній практиці", 20)
    completion = register.record_completion(
        doctor_qualified, new_course, datetime(2026, 10, 12, 14, 0)
    )
    print(
        f"Зараховано курс «{completion.course.title}» для {doctor_qualified.full_name}: "
        f"+{completion.course.points} балів, дата — {completion.completed_at:%d.%m.%Y}."
    )

    # Use case 2: calculate the total for the previous five calendar years.
    print("\n2. Показати суму балів лікаря за 5 років")
    total = register.points_for_last_five_years(doctor_qualified, as_of)
    print(
        f"{doctor_qualified.full_name}: {total} балів за п'ять років "
        f"(норма — 50)."
    )

    # Use case 3: list doctors who have not reached the requirement.
    print("\n3. Показати лікарів, яким бракує балів")
    below = register.doctors_below_requirement(doctors, as_of)
    if not below:
        print("Усі лікарі виконали вимогу.")
    else:
        for doctor, points, missing in below:
            print(f"{doctor.full_name}: {points}/50 балів, бракує {missing}.")

    # Demonstrate an attempted confirmation when the requirement is not met.
    print("\n4. Контроль порушення правила")
    try:
        register.ensure_requirement_met(doctor_below, as_of)
    except QualificationRuleError as error:
        print(f"Підтвердження кваліфікаційної вимоги відхилено: {error}")


if __name__ == "__main__":
    main()
