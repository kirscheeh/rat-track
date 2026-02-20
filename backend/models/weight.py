from database import Base

from sqlalchemy import Column, ForeignKey, Index
from sqlalchemy import Integer, Text, DateTime
from sqlalchemy.orm import relationship

from datetime import datetime

class Weight(Base):
    __tablename__ = "weights"

    id = Column(Integer, primary_key=True, index=True)
    rat_id = Column(Integer, ForeignKey("rats.id", ondelete="CASCADE"))
    
    weight_g = Column(Integer, nullable=False)
    weighed_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    notes = Column(Text, nullable=True)

    rat = relationship("Rat", back_populates="weights")

    __table_args__ = (
        Index('idx_rat_weighed_at', 'rat_id', 'weighed_at'), 
    )

    def __repr__(self):
        return f"<Weight(rat_id={self.rat_id}, weight_g={self.weight_g}, weighed_at={self.weighed_at})>"
