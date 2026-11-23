# CivicLens — User Guide by Role

This guide walks through what each type of user can do in the app, step by step.
Start the backend and frontend (see `README.md` → Setup), then visit
`http://localhost:5173`.

---

## Demo Login Credentials

Created automatically by `python -m app.seed_data` (development only — never reuse
these in production):

| Role | Email | Password |
|---|---|---|
| Admin | `admin@civiclens.gov` | `Admin@12345` |
| Roads & Infrastructure Officer | `officer.roads@civiclens.gov` | `Officer@12345` |
| Electrical Officer | `officer.electrical@civiclens.gov` | `Officer@12345` |
| Sanitation Officer | `officer.sanitation@civiclens.gov` | `Officer@12345` |
| Water & Drainage Officer | `officer.water@civiclens.gov` | `Officer@12345` |
| Public Works Officer | `officer.publicworks@civiclens.gov` | `Officer@12345` |

Citizens aren't seeded — register your own account from the app (Register button).

---

## Public Visitor (no login required)

1. Open the app — you land on the **Home page**, showing the Report → AI Triage →
   Department → Resolution → Verification workflow.
2. Click **Public Dashboard** in the navbar (top right) to see:
   - Summary stats: total/resolved/pending issues, resolution rate, average
     resolution time
   - Charts: issues by category, severity, department, over time, resolution-time
     distribution, open vs resolved
   - A map with anonymized (rounded) issue locations, color-coded by status
   - A "Longest Unresolved Issues" list

No account or login is needed for any of this — it's the platform's public
transparency feature.

---

## Citizen

1. Click **Register**, fill in name/email/phone/password, and submit — you're
   logged in immediately.
2. Click **Report an Issue**:
   - Upload or take a photo — the AI automatically analyzes it and shows "Detected
     Issue: ... / Severity: ... / AI Confidence: ...%" within a couple of seconds
   - Click **Use My Location** and allow the browser's location permission prompt
   - Confirm or correct the category, add a title and description
   - Submit — if a very similar report already exists nearby, you'll see "A similar
     issue has already been reported nearby" with the option to **view the existing
     issue** or **submit as an additional report** instead of creating a duplicate
   - On success, you land on the issue's tracking page with its reference code
     (e.g. `CIVIC-2026-000001`)
3. Click **My Reports** to see all your submitted issues, each with a status badge
   and SLA badge.
4. Open any of your issues to see:
   - A status timeline (Reported → Assigned → Acknowledged → In Progress →
     Resolved → Verified → Closed)
   - Category, severity, department, priority, SLA countdown, location, and the
     AI's explanation of its severity call
   - A full activity log of every status change
5. Once an officer marks your issue **Resolved**, you'll see resolution photos/notes
   and a prompt: **"Was the issue actually fixed?"**
   - **Yes, resolved** → the issue closes
   - **No, still unresolved** → the issue reopens and returns to the officer's queue
6. Click **Notifications** (bell icon with an unread count) to see every update on
   your reports — received, assigned, status changes, resolved, reopened. Clicking
   a notification marks it read and jumps to the related issue.

---

## Department Officer

Log in with one of the officer accounts above (each is tied to one department).

1. Click **Department Queue** in the navbar to see every issue routed to your
   department, with filters for category/severity/status/priority/SLA and a search
   box.
2. Open an issue assigned to your department:
   - Click **Acknowledge** to confirm you've seen it
   - Click **Start Progress** once work begins
   - When done, fill in **resolution notes** and upload a **resolution photo**,
     then **Submit Resolution** — this moves the issue to Resolved and prompts the
     citizen to verify
   - If a citizen disputes the fix, the issue reopens in your queue — click
     **Resume Progress** to pick it back up
3. You can only act on issues belonging to your own department — trying to manage
   another department's issue is blocked by the server, not just hidden in the UI.

---

## Admin

Log in with `admin@civiclens.gov`.

1. Click **Admin** in the navbar for the admin section, with sub-tabs:
   **Dashboard / Issues / Departments / Users / Audit Log**.
2. **Dashboard**: summary metrics — total issues, AI-pending-review count,
   unassigned issues, SLA breaches, high-priority (P1) issues, and a recent-issues
   list.
3. **Issues**: every issue in the system, with the full filter/search bar. Open any
   issue to use the **Admin Override** panel — change its category, severity,
   priority, or reassign its department. Every override is recorded in the audit
   log.
4. **Departments**: create a new department or edit an existing one (name,
   description, category code, contact email).
5. **Users**: create new Officer or Admin accounts (citizens self-register, so this
   is only for staff). Assign officers to a department here.
6. **Audit Log**: a full, timestamped record of every administrative action — who
   did what, to which entity, and the before/after values.

---

## Notes

- Roles are enforced on the backend, not just hidden in the UI — directly calling a
  restricted API endpoint as the wrong role returns a 403, regardless of what the
  frontend shows.
- If the AI provider (Gemini) or image storage (Cloudinary) isn't configured or is
  temporarily unavailable, the app keeps working: issues route to a human-review
  queue instead of failing, and photos fall back to local disk storage.
