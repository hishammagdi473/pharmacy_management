"""Category model for medicine classification."""

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship

from app.database.base import Base, TimestampMixin


class Category(Base, TimestampMixin):
    """Category model for grouping medicines."""
    __tablename__ = "categories"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, comment="Category name (e.g., 'Painkillers')")
    description = Column(String(200), nullable=True, comment="Category description")
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    medicines = relationship("Medicine", back_populates="category")
    
    # Arabic display name mapping
    ARABIC_NAMES = {
        "analgesics": "مسكنات",
        "antibiotics": "مضادات حيوية",
        "vitamins": "فيتامينات",
        "cold": "علاج نزلات البرد",
        "diabetes": "علاج السكري",
        "cardiology": "قلب وأوعية دموية",
        "gastrointestinal": "جهاز هضمي",
        "dermatology": "جلد ووصفات",
        "other": "أخرى",
    }
    
    def __repr__(self):
        return f"<Category {self.name}>"
    
    def get_arabic_name(self) -> str:
        """Get Arabic display name for this category."""
        # Try to map, fall back to English with Arabic context
        key = self.name.lower().replace(" ", "")
        if key in self.ARABIC_NAMES:
            return self.ARABIC_NAMES[key]
        return f"الفئة: {self.name}"