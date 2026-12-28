from fastapi.templating import Jinja2Templates
from fastapi import FastAPI, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from database import engine, SessionLocal
import models
from datetime import date

from database import AsyncSessionLocal

app = FastAPI()
template = Jinja2Templates(directory="templates")
#models.Base.metadata.create_all(bind=engine)

async def get_db():
    
    async with AsyncSessionLocal() as db: 
        yield db

@app.get("/", response_class=HTMLResponse)
async def read_root (request: Request, db: AsyncSession = Depends(get_db)):
    stmt = select(models.PokerSession).order_by(models.PokerSession.session_date, 
                                                models.PokerSession.id)
    sessions = (await db.scalars(stmt)).all()
    total_profit = 0
    total_hand = 0
    total_minute = 0
    hourly_rate = 0
    

    labels = []
    bankroll_data = []

    for session in sessions:
        total_profit += session.profit
        total_hand += session.hands
        total_minute += session.minutes
        total_profit = round(total_profit, 2)
        bankroll_data.append(total_profit)
        labels.append(session.session_date.strftime("%d.%m.%Y"))


    
        
    total_hours = round(total_minute / 60, 1)

    if total_hours > 0:
            hourly_rate = total_profit / total_hours
    hourly_rate = round(hourly_rate, 2)
    
    amount_sessions = len(sessions)

    return template.TemplateResponse(request, "index.html", 
                                     {'sessions':sessions, 
                                      'profit': total_profit, 
                                      'hands': total_hand, 
                                      'hours': total_hours, 
                                      'labels': labels, 
                                      'bankroll_data': bankroll_data,
                                      'hourly_rate': hourly_rate,
                                      'amount_sessions': amount_sessions,
                                      'today': date.today().isoformat()
                                      })

@app.post ("/add")
async def add_session(room: str = Form(...), 
                buy_in: float = Form(...), 
                cash_out: float = Form(...), 
                hands: int = Form(...), 
                minutes: int = Form(...),
                session_date: date = Form(...), 
                db: AsyncSession = Depends(get_db)):
 
    profit =  cash_out - buy_in 

    profit = round(profit, 2)

    new_session = models.PokerSession(profit = profit, 
                        room = room,
                        buy_in = buy_in,
                        cash_out  =cash_out,
                        hands  =hands,
                        minutes = minutes,
                        session_date=session_date)
    
                    
    db.add(new_session) 
    await db.commit()              
    
    return RedirectResponse(url="/", status_code=303)

@app.post("/delete/{session_id}")
async def delete_session(session_id: int, db: AsyncSession = Depends(get_db)):
    session_to_delete = await db.get(models.PokerSession, session_id)
    if session_to_delete:
        #(помечает запись на удаление
        await db.delete(session_to_delete)
        #физически удаляет ее из файла poker.db
        await db.commit()

    return RedirectResponse(url="/", status_code=303)

@app.get("/edit/{session_id}", response_class=HTMLResponse)
async def edit_session(request: Request, session_id: int, 
                       db: AsyncSession = Depends(get_db)):
    
    session = await db.get(models.PokerSession, session_id)
    if session is None:
        return (RedirectResponse(url="/", status_code=303))
    return template.TemplateResponse(request, "edit.html", {"session": session})

@app.post("/edit/{session_id}")
async def post_edit_session(session_id: int,
                    room: str = Form(...), 
                    buy_in: float = Form(...), 
                    cash_out: float = Form(...), 
                    hands: int = Form(...), 
                    minutes: int = Form(...),
                    session_date: date = Form(...), 
                    db: AsyncSession = Depends(get_db)):
    
    session = await db.get(models.PokerSession, session_id)
    profit = round(cash_out - buy_in, 2)
    if session:
        session.room = room
        session.buy_in = buy_in
        session.cash_out = cash_out
        session.hands = hands
        session.minutes = minutes
        session.session_date = session_date
        session.profit = profit
    await db.commit()
    return RedirectResponse(url="/", status_code=303)

    

