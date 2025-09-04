from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel

class AgentBase(BaseModel):
    pass

class Agent(AgentBase):
    agent_id: Optional[str] = None
    model: Optional[str] = None
    input: Any
    output: Any
    duration: Optional[int] = None
    chained: Optional[str] = None