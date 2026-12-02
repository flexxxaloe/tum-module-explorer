from pydantic import BaseModel, ConfigDict, Field


class SearchRequest(BaseModel):
    query: str
    
class Course(BaseModel):

    model_config = ConfigDict(validate_by_name=True)
    
    id: int
    tumNodeId: str = Field(validation_alias="tum_node_id")
    title: str
    ects: int | None = None
    category: str
    categoryPath: str | None = Field(
        default=None, validation_alias="category_path"
    )
    courseUrl: str | None = Field(
        default=None, validation_alias="course_url"
    )
    semester: str
    available: bool
    content: str | None = None
    previousKnowledge: str | None = Field(
        default=None, validation_alias="previous_knowledge"
    )
    objective: str | None = None
    teachingMethod: str | None = Field(
        default=None, validation_alias="teaching_method"
    )
    registration: str | None = None
    note: str | None = None

class UsedData(BaseModel):
    title: str
    category: str
    content: str | None
    previousKnowledge: str | None
    objective: str | None
    teachingMethod: str | None

class CourseRecommendation(BaseModel):
    course_id: int = Field(
        description="Exact course ID from the provided data"
    )
    relevance_explanation: str = Field(description="2-3 sentences explaining why this fits the user's request")

class RecommendationResponse(BaseModel):
    recommendations: list[CourseRecommendation]
    
    fallback_message: str | None = Field(
        default=None,
        description="Filled ONLY if no courses in the context match the user's request"
    )

class EnrichedRecommendation(BaseModel):
    id: int
    title: str
    ects: int | None
    category: str
    courseUrl: str | None
    relevance_explanation: str

class EnrichedRecommendationResponse(BaseModel):
    recommendations: list[EnrichedRecommendation]
    fallback_message: str | None = None