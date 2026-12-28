from database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Date

from datetime import date

class PokerSession(Base):
    __tablename__ = "poker_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    room: Mapped[str] = mapped_column()
    buy_in: Mapped[float] = mapped_column()
    cash_out: Mapped[float] = mapped_column()
    profit: Mapped[float] = mapped_column()
    hands: Mapped[int] = mapped_column()
    minutes: Mapped[int] = mapped_column()
    session_date:Mapped[date] = mapped_column(Date, default=date.today)
    
    


