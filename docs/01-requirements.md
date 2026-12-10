# Requirements

## Actors
Patient, Doctor, Administrator.

## Patient requirements
- PR1 Register and log in securely.
- PR2 Browse doctors by name/specialty and fee.
- PR3 See free time slots for a doctor on a chosen date.
- PR4 Book an appointment with a reason for visit.
- PR5 View own appointments and their status.
- PR6 Cancel a Pending/Confirmed appointment.

## Doctor requirements
- DR1 Log in to a personal dashboard.
- DR2 View own appointments sorted by date/time.
- DR3 Confirm, complete or cancel appointments.

## Administrator requirements
- AR1 Add doctors (name, specialty, fee, login).
- AR2 View and manage all appointments.

## Non-functional requirements
- Passwords stored hashed; role-based access control.
- No double-booking (enforced by a DB unique index).
- Works on any modern browser, desktop or mobile.
- Simple setup: Python + SQLite only.

## Appointment status lifecycle
`Pending -> Confirmed -> Completed`; `Pending/Confirmed -> Cancelled`.
