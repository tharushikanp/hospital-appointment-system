# 🏥 Hospital Appointment Management System

A web-based system that replaces manual, phone and walk-in appointment booking with a simple online process. Patients book free time slots, doctors manage their schedules, and administrators oversee the whole system.

Built with **Python, Flask and SQLite**, and documented with full process analysis and **UML diagrams** (activity, sequence, use case and ER).

---

## 📌 Table of Contents
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [System Roles](#-system-roles)
- [Booking Process](#-booking-process)
- [Existing vs Proposed System](#-existing-vs-proposed-system)
- [UML Diagrams](#-uml-diagrams)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Demo Accounts](#-demo-accounts)
- [Testing](#-testing)
- [Documentation](#-documentation)
- [Future Enhancements](#-future-enhancements)

---

## 🎨 User Interface

The interface has been refreshed with a responsive CarePoint Health theme, modern sign-in and registration screens, appointment dashboard cards, status labels, mobile-friendly tables, and interactive booking time-slot selection. Styles and JavaScript are stored in `static/css/` and `static/js/`.

## ✨ Features

**Patient**
- Register and log in securely
- Browse doctors by name, specialty and fee
- See only the free time slots for a chosen doctor and date
- Book an appointment with a reason for the visit
- Track appointment status (Pending / Confirmed / Completed / Cancelled)
- Cancel an appointment

**Doctor**
- Personal dashboard with all appointments, sorted by date and time
- Confirm, complete or cancel appointments

**Administrator**
- Add new doctors (name, specialty, fee, login)
- View and manage every appointment in the system

**System**
- Double-booking is prevented by a database unique constraint
- Passwords are stored hashed
- Role-based access control
- Responsive layout with light and dark mode support

---

## 🛠 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |
| Diagrams | Mermaid (rendered natively by GitHub) |
| Testing | Python `unittest` |

---

## 👥 System Roles

| Role | Main capabilities |
|---|---|
| Patient | Register, book, view and cancel own appointments |
| Doctor | View own schedule, confirm, complete or cancel appointments |
| Admin | Add doctors, manage all appointments |

---

## 🔄 Booking Process

1. Patient registers (once) and logs in.
2. Patient opens **Book**, selects a doctor and a date.
3. System lists only the free 30-minute slots (09:00 – 16:30).
4. Patient picks a slot, enters a reason and submits.
5. System validates the request and saves it as **Pending**.
6. Doctor **Confirms** the appointment.
7. After the visit the doctor marks it **Completed**.
8. Patient or doctor may **Cancel** before completion, which frees the slot again.

**Status lifecycle:** `Pending → Confirmed → Completed`, and `Pending / Confirmed → Cancelled`.

---

## ⚖️ Existing vs Proposed System

| Aspect | Existing (manual) | Proposed (this system) |
|---|---|---|
| Booking | Queue at the counter or phone call | Online, 24/7 |
| Availability | Staff checks a paper diary | Real-time free slots |
| Double booking | Common, caused by human error | Prevented by database constraint |
| Records | Paper registers, hard to search | Central, searchable database |
| Status updates | Patient must call to ask | Status visible on dashboard |
| Cancellation | Phone call, slot often wasted | One click, slot released |
| Security | Open paper files | Hashed passwords, role-based access |

Full analysis: [docs/03-system-analysis.md](docs/03-system-analysis.md)

---

## 📊 UML Diagrams

### Activity Diagram: Booking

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

### Sequence Diagram: Book Appointment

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

More diagrams (use case, doctor confirmation, ER): [docs/04-diagrams.md](docs/04-diagrams.md)

---

## 📁 Project Structure

```
hospital-appointment-system/
├── app.py                  # Flask application (routes, database, logic)
├── requirements.txt        # Python dependencies
├── templates/              # HTML pages (Jinja2)
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── book.html
│   └── dashboard.html
├── tests/
│   └── test_app.py         # Automated test of the booking flow
├── docs/
│   ├── 01-requirements.md
│   ├── 02-booking-process.md
│   ├── 03-system-analysis.md
│   └── 04-diagrams.md
└── README.md
```

---

## 🚀 Getting Started

**Prerequisites:** Python 3.9 or higher and Git.

```bash
# 1. Clone the repository
git clone https://github.com/tharushikanp/hospital-appointment-system.git
cd hospital-appointment-system

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate           # Windows
source venv/bin/activate        # Mac / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The SQLite database and demo accounts are created automatically on first run.

---

## 🔑 Demo Accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@hospital.local | admin123 |
| Doctor | silva@hospital.local | doctor123 |
| Doctor | perera@hospital.local | doctor123 |
| Patient | Register on the site | (your own) |

> ⚠️ These are demo credentials only. Set a strong `SECRET_KEY` environment variable and change all passwords before any real deployment.

---

## 🧪 Testing

```bash
python -m unittest discover tests
```

The test registers a patient, books a slot, checks that double booking is rejected, and confirms the appointment as a doctor.

---

## 📚 Documentation

| Document | Description |
|---|---|
| [Requirements](docs/01-requirements.md) | Patient, doctor, admin and non-functional requirements |
| [Booking process](docs/02-booking-process.md) | Step-by-step appointment booking flow |
| [System analysis](docs/03-system-analysis.md) | Existing vs proposed system comparison |
| [UML diagrams](docs/04-diagrams.md) | Use case, activity, sequence and ER diagrams |

---

## 🔮 Future Enhancements

- SMS and email appointment reminders
- Online payment of consultation fees
- Patient medical history and prescriptions
- Doctor availability and leave management
- Reports and dashboards for administrators
- Deployment with a production database (PostgreSQL)

---

## 👩‍💻 Author

**Tharushika Perera**
GitHub: [@tharushikanp](https://github.com/tharushikanp)

*Created as a Process Analysis, Documentation and UML project.*
