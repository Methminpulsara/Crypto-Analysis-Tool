from pydantic import BaseModel , Field
from typing import List


class CryptoAnalysisRequest(BaseModel):
    coins : List[str] = Field(...,description="bla bla bla ")