from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

class PriceData(SQLModel, table=True):
    __tablename__ = "price_data"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    stock: str = Field(index=True)
    date: datetime = Field(index=True)
    open: float
    high: float
    low: float
    close: float
    volume: int

class Signal(SQLModel, table=True):
    __tablename__ = "signals"

    id: Optional[int] = Field(default=None, primary_key=True)
    stock: str = Field(index=True)
    timestamp: datetime = Field(index=True)
    signal_type: str  # 'B' or 'S'
    condition_layer: str  # 'base', 'pct_1', 'pct_2', etc.
    price: float

# Rankings will be computed dynamically for MVP as requested, 
# but we can define a Read model for API responses if needed.
