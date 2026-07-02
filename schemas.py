from pydantic import BaseModel, Field, field_validator
from typing import Annotated, Optional
import datetime


class Task(BaseModel):
    task_no: Annotated[
        str,
        Field(
            ...,
            description="This is only the serial number provided to your task",
            examples=["T1"],
        ),
    ]
    title: Annotated[
        str,
        Field(
            ...,
            description="This is the main taskthat you wish to accomplish",
            examples=["code", "buying milk"],
        ),
    ]
    date: Annotated[
        str,
        Field(
            ...,
            description="Enter the date(YYYY-MM-DD) you wish to perform this task on",
            examples=["2026-6-19"],
        ),
    ]

    @field_validator("date")
    @classmethod
    def date_validator(cls, value: str) -> str:
        if isinstance(value, str):
            try:
                parsed_date = datetime.datetime.strptime(value, "%Y-%m-%d").date()
                return parsed_date.strftime("%d%B").upper()
            except ValueError:
                raise ValueError("Date must be of form YYYY-MM-DD")
        else:
            raise TypeError("Input must be a YYYY-MM-DD string")


class UpdatedTask(BaseModel):
    title: Annotated[
        Optional[str],
        Field(
            description="This is the main taskthat you wish to accomplish",
            examples=["code", "buying milk"],
        ),
    ]
    date: Annotated[
        Optional[str],
        Field(
            description="Enter the date(YYYY-MM-DD) you wish to perform this task on",
            examples=["2026-6-19"],
        ),
    ]

    @field_validator("date")
    @classmethod
    def date_validator(cls, value: str) -> str:
        if isinstance(value, str):
            try:
                parsed_date = datetime.datetime.strptime(value, "%Y-%m-%d").date()
                return parsed_date.strftime("%d%B").upper()
            except ValueError:
                raise ValueError("Date must be of form YYYY-MM-DD")
        else:
            raise TypeError("Input must be a YYYY-MM-DD string")
