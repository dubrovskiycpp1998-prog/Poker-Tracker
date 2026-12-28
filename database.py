from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./poker.db"

#Создание подключения к базе данных (например, SQLite)
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)

#Создание сессии для работы с данными
SessionLocal = AsyncSessionLocal = async_sessionmaker(bind=engine, 
                                                      class_=AsyncSession, 
                                                      expire_on_commit=False)

# 1. Создание базового класса моделей
class Base(DeclarativeBase):
    pass




