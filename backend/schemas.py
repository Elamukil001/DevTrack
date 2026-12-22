from datetime import date
from typing import Annotated, Literal
from pydantic import BaseModel, Field, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class ProjectInput(BaseModel):
    name: Name
    description: str = Field(default="", max_length=1000)


class TaskInput(BaseModel):
    title: Name
    project_id: int = Field(gt=0)
    priority: Literal["Low", "Medium", "High"] = "Medium"
    status: Literal["To do", "In progress", "Done"] = "To do"
    deadline: date | None = None


class SnippetInput(BaseModel):
    title: Name
    language: Name
    # Preserve indentation while rejecting blank snippets.
    code: str = Field(pattern=r"\S", max_length=50000)


class StudyInput(BaseModel):
    technology: Name
    topic: Name
    hours: float = Field(ge=0, le=100000)
    progress: int = Field(ge=0, le=100)


class ProjectRead(ProjectInput):
    id: int


class TaskRead(TaskInput):
    id: int
    completed_on: date | None


class SnippetRead(SnippetInput):
    id: int


class StudyRead(StudyInput):
    id: int
