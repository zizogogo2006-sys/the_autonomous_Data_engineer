from typing import List
from pydantic import BaseModel

class ColumnSchema(BaseModel):
    name: str
    sql_type: str
    description: str

class TableSchema(BaseModel):
    table_name: str
    columns: List[ColumnSchema]
