import type { IssueCategory, IssueSeverity } from "./issue";

export interface AIAnalysis {
  category: IssueCategory;
  severity: IssueSeverity;
  confidence: number;
  summary: string;
  needs_review: boolean;
}
