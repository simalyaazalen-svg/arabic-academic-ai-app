from pydantic import BaseModel, Field
from typing import Literal


class ProcessRequest(BaseModel):
    text: str = Field(..., min_length=3, max_length=60000)


class Section(BaseModel):
    level: Literal[1, 2, 3] = 1
    title: str = Field(..., min_length=1)
    paragraphs: list[str] = Field(default_factory=list)


class ProcessedDocument(BaseModel):
    title: str = Field(..., min_length=1)
    subtitle: str = ""
    language: Literal["ar"] = "ar"
    abstract: str = ""
    keywords: list[str] = Field(default_factory=list)
    sections: list[Section] = Field(default_factory=list)


class ProcessResponse(BaseModel):
    job_id: str
    title: str
    html: str
    pdf_url: str
    docx_url: str
