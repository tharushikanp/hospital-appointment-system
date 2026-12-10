# Appointment Booking Process

1. Patient registers (once) and logs in.
2. Patient opens **Book**, selects a doctor and a date.
3. System lists only free 30-minute slots (09:00-16:30).
4. Patient picks a slot, enters a reason, submits.
5. System validates (future date, valid slot, doctor exists) and saves as **Pending**.
   If another patient took the slot meanwhile, the DB rejects it and the patient is asked to choose again.
6. Doctor sees the request and **Confirms** it.
7. After the visit the doctor marks it **Completed**.
8. Patient or doctor may **Cancel** before completion; the slot becomes free again.
