import enum


class AccountRole(str, enum.Enum):
    """Authorization roles matching auth-service JWT claims."""

    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class TokenType(str, enum.Enum):
    """JWT token types."""

    ACCESS = "access"
    REFRESH = "refresh"


class AttendanceStatus(str, enum.Enum):
    """Daily attendance status values."""

    PRESENT = "present"
    LATE = "late"
    ABSENT = "absent"
    HALF_DAY = "half_day"
    ON_LEAVE = "on_leave"
    HOLIDAY = "holiday"


class CheckInSource(str, enum.Enum):
    """Source/channel used for attendance check-in or check-out."""

    WEB = "web"
    MOBILE = "mobile"
    BIOMETRIC = "biometric"
    MANUAL = "manual"


class HolidayType(str, enum.Enum):
    """Holiday classification types."""

    PUBLIC = "public"
    COMPANY = "company"
    REGIONAL = "regional"
