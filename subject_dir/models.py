# Create your models here.
from pydantic import BaseModel


class SubjectDirResponse(BaseModel):
    lastUpdated: str
    subject: SubjectTitle
    keys: dict[str, str]
    data: list[SubjectDirCourseMin]


class SubjectTitle(BaseModel):
    en: str
    cy: str


class SubjectDirCourseMin(BaseModel):
    i: str
    l: int
    n: int | None = None
    g: str
    d: int
    f: int
    y: int
    e: str
    w: str | None = None
    ix: str
    iw: str | None = None
    s: list[str]


class SubjectDirCourse(BaseModel):
    title: str
    institution: str
    length: int | None = None
    mode: str
    url: str
