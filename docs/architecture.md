# System Design

Diagrams use Mermaid (view with a Mermaid extension in VS Code, or on GitHub).

## Architecture
```mermaid
flowchart TB
  U[User in browser] --> UI[Streamlit pages + CSS]
  UI --> V[validators.py]
  V --> QG[question_generator.py]
  V --> MI[mock_interview.py]
  QG --> PE[prompt_engineering.py]
  MI --> PE
  QG --> GC[gemini_client.py]
  MI --> GC
  GC <--> API[(Google Gemini API)]
  UI --> DB[database.py] --> SQL[(SQLite)]
  UI --> PDF[pdf_generator.py]
```

## Data flow diagram, level 0
```mermaid
flowchart LR
  U[Candidate] -- choices, answers --> S((Interview system))
  S -- questions, feedback, PDF --> U
  S -- prompt --> G[Gemini API]
  G -- JSON --> S
```

## Data flow diagram, level 1
```mermaid
flowchart LR
  U[Candidate] --> P1((1 Validate input))
  P1 --> P2((2 Generate questions))
  P2 <--> G[Gemini]
  P2 --> P3((3 Mock interview))
  P3 <--> G
  P2 --> P4((4 Save history))
  P3 --> P4
  P4 <--> D[(D1 interviews.db)]
  D --> P5((5 Export PDF)) --> U
```

## Flowchart: question generation
```mermaid
flowchart TD
  A([Start]) --> B[Select options] --> C{Input valid?}
  C -- No --> D[Show error] --> B
  C -- Yes --> E[Build prompt] --> F[Call Gemini] --> G{Success?}
  G -- Temporary error, retries left --> H[Wait 1s, 2s] --> F
  G -- No --> I[Show clear error] --> B
  G -- Yes --> J{JSON valid?}
  J -- No, first time --> F
  J -- No again --> I
  J -- Yes --> K[Remove duplicates and unfair questions] --> L{Enough?}
  L -- No --> M[One top-up request] --> N[Display cards]
  L -- Yes --> N
  N --> O([Save / PDF / Regenerate])
```

## State diagram: mock interview
```mermaid
stateDiagram-v2
  [*] --> Setup
  Setup --> Answering: questions generated
  Answering --> Feedback: submit (success) or skip
  Answering --> Answering: invalid input or API error
  Feedback --> Answering: next question
  Feedback --> Summary: after last question
  Answering --> Summary: end interview
  Summary --> Setup: new interview
```

## Database (ER diagram)
```mermaid
erDiagram
  SESSIONS ||--o{ QUESTIONS : has
  QUESTIONS ||--o| RESPONSES : answered_by
  RESPONSES ||--o| FEEDBACK : receives
  SESSIONS { int id PK
    text created_at
    text session_type
    text job_role
    text difficulty
    text interview_type
    text experience
    text skills
    text model }
  QUESTIONS { int id PK
    int session_id FK
    int position
    text question
    text suggested_answer
    text difficulty
    text topic
    text category }
  RESPONSES { int id PK
    int question_id FK
    text answer
    int skipped }
  FEEDBACK { int id PK
    int response_id FK
    text feedback
    text strengths
    text weaknesses
    text suggestions
    int estimated_score }
```
Deleting a session cascades to its questions, responses and feedback.
