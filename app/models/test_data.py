from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from bson import ObjectId
from datetime import datetime

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema: Dict[str, Any]):
        field_schema.update(type="string")


class TestData(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id")
    device_id: PyObjectId
    test_name: str
    test_date: datetime = Field(default_factory=datetime.utcnow)
    status: str  # "pass" or "fail"
    reason: Optional[str] = None
    fix_suggestions: Optional[str] = None
    log_data: Optional[Dict[str, Any]] = None

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda dt: dt.isoformat()
        }
