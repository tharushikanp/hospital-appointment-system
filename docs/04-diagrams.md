# UML Diagrams
(Rendered automatically by GitHub using Mermaid.)

## Use Case Diagram
```mermaid
flowchart LR
  P([Patient]) --> UC1(Register / Login)
  P --> UC2(Book appointment)
  P --> UC3(View appointments)
  P --> UC4(Cancel appointment)
  D([Doctor]) --> UC1
  D --> UC5(View schedule)
  D --> UC6(Confirm / Complete / Cancel)
  A([Admin]) --> UC1
  A --> UC7(Add doctor)
  A --> UC8(Manage all appointments)
```

## Activity Diagram - Booking
```mermaid
flowchart TD
  S([Start]) --> L[Patient logs in]
  L --> D[Select doctor and date]
  D --> F[System shows free slots]
  F --> Q{Free slot available?}
  Q -- No --> D
  Q -- Yes --> R[Select slot, enter reason, submit]
  R --> V{Valid and still free?}
  V -- No --> D
  V -- Yes --> SV[Save appointment as Pending]
  SV --> C{Doctor confirms?}
  C -- Yes --> CF[Status Confirmed]
  C -- No --> CX[Status Cancelled]
  CF --> VS[Doctor completes visit]
  VS --> E([End])
  CX --> E
```

## Sequence Diagram - Book Appointment
```mermaid
sequenceDiagram
  actor Patient
  participant UI as Web UI
  participant App as Flask App
  participant DB as SQLite
  Patient->>UI: Choose doctor + date
  UI->>App: GET /slots
  App->>DB: Select booked times
  DB-->>App: Booked times
  App-->>UI: Free slots
  Patient->>UI: Submit slot + reason
  UI->>App: POST /book
  App->>App: Validate input
  App->>DB: INSERT appointment (Pending)
  alt slot taken
    DB-->>App: Unique constraint error
    App-->>UI: Slot taken message
  else success
    DB-->>App: OK
    App-->>UI: Redirect to dashboard
  end
```

## Sequence Diagram - Doctor Confirms
```mermaid
sequenceDiagram
  actor Doctor
  participant App as Flask App
  participant DB as SQLite
  Doctor->>App: POST /status/id/Confirmed
  App->>DB: Check doctor owns appointment
  App->>DB: UPDATE status
  App-->>Doctor: Dashboard with updated status
```

## Class / ER Diagram
```mermaid
erDiagram
  USERS ||--o| DOCTORS : "is a"
  USERS ||--o{ APPOINTMENTS : books
  DOCTORS ||--o{ APPOINTMENTS : receives
  USERS { int id string name string email string password string role }
  DOCTORS { int id int user_id string specialty float fee }
  APPOINTMENTS { int id int patient_id int doctor_id string date string time string reason string status }
```
