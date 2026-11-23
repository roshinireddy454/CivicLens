# CivicLens — Architecture Diagrams

## 1. System Architecture

```mermaid
graph TD
    Citizen["Citizen / Officer / Admin"] -->|HTTPS| Frontend["React Frontend<br/>(Vite + TypeScript + Tailwind)"]
    Frontend -->|REST API, JWT auth| Backend["FastAPI Backend"]

    Backend --> DB[("PostgreSQL")]
    Backend --> AISvc["AI Service<br/>(abstraction)"]
    Backend --> StorageSvc["Storage Service<br/>(abstraction)"]
    Backend --> EmailSvc["Email Service<br/>(abstraction)"]

    AISvc --> Gemini["Gemini Vision"]
    AISvc -.on failure.-> LocalAI["Local fallback<br/>(NEEDS_REVIEW)"]

    StorageSvc --> Cloudinary["Cloudinary"]
    StorageSvc -.alternative.-> LocalDisk["Local disk"]

    EmailSvc --> Console["Console log (default)"]
    EmailSvc -.optional.-> SMTP["Real SMTP provider"]

    Public["Public Visitor<br/>(no login)"] -->|read-only| Frontend
```

Each abstraction (`AIService`, `StorageService`, `EmailService`) is a single
interface the rest of the app depends on — swapping Gemini for another vision model,
or Cloudinary for S3, or console logging for real SMTP, never touches business
logic. Every AI or email failure degrades gracefully instead of blocking the user.

## 2. Backend Request Flow (Clean Architecture Layers)

```mermaid
graph LR
    Route["Routes<br/>(FastAPI routers)"] --> Service["Services<br/>(business logic)"]
    Service --> Repo["Repositories<br/>(data access)"]
    Repo --> Models["SQLAlchemy Models"]
    Models --> DB[("PostgreSQL")]

    Route -.auth/role check.-> Middleware["Middleware<br/>(JWT + RBAC)"]
    Service -.AI classification.-> AI["AI Triage Service"]
    Service -.image upload.-> Storage["Storage Service"]
    Service -.status change.-> Notify["Notification Service"]
```

Routes never contain business logic — they validate input, delegate to a service,
and shape the response. Services coordinate repositories and cross-cutting concerns
(AI triage, duplicate detection, SLA, notifications, audit logging).

## 3. Civic Issue Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Reported: Citizen submits report
    Reported --> AI_Triaged: AI classifies (no department match)
    Reported --> Assigned: AI classifies + routes to department
    Reported --> Needs_Review: Low AI confidence / AI unavailable
    Needs_Review --> Assigned: Admin manually assigns
    AI_Triaged --> Assigned: Admin manually assigns
    Assigned --> Acknowledged: Officer acknowledges
    Acknowledged --> In_Progress: Officer starts work
    In_Progress --> Resolved: Officer submits evidence + notes
    Resolved --> Verified: Citizen confirms fix
    Resolved --> Reopened: Citizen disputes fix
    Reopened --> In_Progress: Officer resumes work
    Verified --> Closed: Auto-closed after verification
    Closed --> [*]
```

Every transition is recorded in `issue_status_history` (old status, new status, who
changed it, when, and an optional comment) for a complete audit trail.

## 4. Duplicate Detection Scoring

```mermaid
flowchart TD
    A["New report submitted"] --> B["Search issues within 100m,<br/>same category, last 30 days,<br/>not already Closed/Verified"]
    B --> C{"Any candidates?"}
    C -->|No| D["Create as new issue"]
    C -->|Yes| E["Score = geo_similarity * 0.4<br/>+ image_similarity * 0.4<br/>+ category_similarity * 0.2"]
    E --> F{"Score >= 0.6?"}
    F -->|No| D
    F -->|Yes| G["Show citizen: 'Similar issue already reported'"]
    G --> H["View Existing Issue"]
    G --> I["Submit as Additional Report"]
    I --> J["Create new issue (own record)<br/>+ link via duplicate_reports<br/>+ increment original's report_count<br/>+ escalate priority if count is high"]
```

## 5. Core Database Schema

```mermaid
erDiagram
    USERS ||--o{ CIVIC_ISSUES : reports
    DEPARTMENTS ||--o{ CIVIC_ISSUES : "routed to"
    DEPARTMENTS ||--o{ USERS : "officer belongs to"
    CIVIC_ISSUES ||--o{ ISSUE_STATUS_HISTORY : has
    CIVIC_ISSUES ||--o{ ISSUE_ASSIGNMENTS : has
    CIVIC_ISSUES ||--o{ DUPLICATE_REPORTS : "linked as original/duplicate"
    CIVIC_ISSUES ||--o{ NOTIFICATIONS : triggers
    USERS ||--o{ NOTIFICATIONS : receives
    USERS ||--o{ AUDIT_LOGS : performs

    USERS {
        uuid id PK
        string name
        string email
        string password_hash
        enum role
        uuid department_id FK
    }
    DEPARTMENTS {
        uuid id PK
        string name
        string category
    }
    CIVIC_ISSUES {
        uuid id PK
        int sequence_number
        enum category
        enum severity
        enum priority
        enum status
        float latitude
        float longitude
        string image_url
        string image_phash
        int report_count
        uuid department_id FK
        uuid reported_by FK
    }
    ISSUE_STATUS_HISTORY {
        uuid id PK
        uuid issue_id FK
        enum old_status
        enum new_status
        uuid changed_by FK
    }
    ISSUE_ASSIGNMENTS {
        uuid id PK
        uuid issue_id FK
        uuid department_id FK
        uuid assigned_to FK
    }
    DUPLICATE_REPORTS {
        uuid id PK
        uuid original_issue_id FK
        uuid duplicate_issue_id FK
        float similarity_score
    }
    NOTIFICATIONS {
        uuid id PK
        uuid user_id FK
        uuid issue_id FK
        enum type
        bool is_read
    }
    AUDIT_LOGS {
        uuid id PK
        uuid admin_id FK
        string action
        string entity_type
        uuid entity_id
    }
```
