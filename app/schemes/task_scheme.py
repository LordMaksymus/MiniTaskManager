from pydantic import (BaseModel, Field, ConfigDict, model_validator)

class TaskBase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    title: str = Field(
        min_length=1, 
        max_length=100
    )
    
    text:str
    
    is_done: bool = False
    
class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    
class TaskCreate(TaskBase):
    pass

class TaskUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    text: str | None = None

    is_done: bool | None = None

    @model_validator(mode="after")
    def validate_update(self):

        for field in self.model_fields_set:

            if getattr(self, field) is None:
                raise ValueError(
                    f"{field} cannot be null"
                )

        return self
