from dataclasses import dataclass
from datetime import date, time, timedelta


@dataclass
class Task:
    id: int
    chat_id: int
    title: str
    days: int
    remind_at: time
    start_date: date

    @property
    def end_date(self) -> date:
        return self.start_date + timedelta(days=self.days - 1)


@dataclass
class Mark:
    task_id: int
    day: date  

@dataclass
class Stats:
    done_days: list[date]    
    missed_days: list[date]  
    left: int               
    percent: int             
    days_to_end: int         