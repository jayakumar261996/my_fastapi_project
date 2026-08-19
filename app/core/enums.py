from enum import Enum


class RoleEnum(str, Enum):
    """User roles in the system"""
    USER = "user"
    ADMIN = "admin"
    SUPERADMIN = "superadmin"


class ItemCategoryEnum(str, Enum):
    """Item categories/types"""
    LAPTOP = "laptop"
    MOBILE = "mobile"
    TABLET = "tablet"
    ID_CARD = "id_card"
    CHARGER = "charger"
    KEYBOARD = "keyboard"
    MOUSE = "mouse"
    MONITOR = "monitor"
    HEADPHONES = "headphones"
    DOCKING_STATION = "docking_station"
    OTHER = "other"


class ItemConditionEnum(str, Enum):
    """Item condition status"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class AssignmentStatusEnum(str, Enum):
    """Item assignment status"""
    ASSIGNED = "assigned"
    RETURNED = "returned"
    DAMAGED = "damaged"
    LOST = "lost"


class DamageSeverityEnum(str, Enum):
    """Damage severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
