from app.models.civic_issue import IssueCategory

CATEGORY_TO_DEPARTMENT: dict[IssueCategory, str] = {
    IssueCategory.POTHOLE: "Roads & Infrastructure",
    IssueCategory.ROAD_DAMAGE: "Roads & Infrastructure",
    IssueCategory.BROKEN_STREETLIGHT: "Electrical",
    IssueCategory.GARBAGE: "Sanitation",
    IssueCategory.OVERFLOWING_BIN: "Sanitation",
    IssueCategory.WATER_LEAK: "Water & Drainage",
    IssueCategory.BLOCKED_DRAIN: "Water & Drainage",
    IssueCategory.DAMAGED_PUBLIC_INFRASTRUCTURE: "Public Works",
}


def resolve_department_name(category: IssueCategory) -> str | None:
    return CATEGORY_TO_DEPARTMENT.get(category)
