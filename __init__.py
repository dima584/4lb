"""Doctor professional-development module."""

from .models import Course, CourseCompletion, Doctor, QualificationRuleError
from .register import PERIOD_YEARS, REQUIRED_POINTS, QualificationRegister

__all__ = [
    "Course",
    "CourseCompletion",
    "Doctor",
    "PERIOD_YEARS",
    "QualificationRegister",
    "QualificationRuleError",
    "REQUIRED_POINTS",
]
