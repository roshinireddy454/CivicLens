"""Development seed data. Run with: python -m app.seed_data

Demo credentials (development only — never use real personal data or reuse these
in production):
  Admin:               admin@civiclens.gov / Admin@12345
  Roads officer:       officer.roads@civiclens.gov / Officer@12345
  Electrical officer:  officer.electrical@civiclens.gov / Officer@12345
  Sanitation officer:  officer.sanitation@civiclens.gov / Officer@12345
  Water officer:       officer.water@civiclens.gov / Officer@12345
  Public Works officer: officer.publicworks@civiclens.gov / Officer@12345
"""

from app.config.database import SessionLocal
from app.models.department import Department
from app.models.user import User, UserRole
from app.utils.security import hash_password

DEPARTMENTS = [
    {
        "name": "Roads & Infrastructure",
        "description": "Handles potholes, road damage, and general road infrastructure issues.",
        "category": "ROADS",
        "contact_email": "roads@civiclens.gov",
    },
    {
        "name": "Electrical",
        "description": "Handles broken or unsafe streetlights and public electrical infrastructure.",
        "category": "ELECTRICAL",
        "contact_email": "electrical@civiclens.gov",
    },
    {
        "name": "Sanitation",
        "description": "Handles garbage accumulation and overflowing public bins.",
        "category": "SANITATION",
        "contact_email": "sanitation@civiclens.gov",
    },
    {
        "name": "Water & Drainage",
        "description": "Handles water leaks and blocked drains.",
        "category": "WATER_DRAINAGE",
        "contact_email": "water@civiclens.gov",
    },
    {
        "name": "Public Works",
        "description": "Handles damaged public infrastructure and other civic issues.",
        "category": "PUBLIC_WORKS",
        "contact_email": "publicworks@civiclens.gov",
    },
]


DEMO_USERS = [
    {
        "name": "Admin User",
        "email": "admin@civiclens.gov",
        "password": "Admin@12345",
        "role": UserRole.ADMIN,
        "department_name": None,
    },
    {
        "name": "Roads Officer",
        "email": "officer.roads@civiclens.gov",
        "password": "Officer@12345",
        "role": UserRole.DEPARTMENT_OFFICER,
        "department_name": "Roads & Infrastructure",
    },
    {
        "name": "Electrical Officer",
        "email": "officer.electrical@civiclens.gov",
        "password": "Officer@12345",
        "role": UserRole.DEPARTMENT_OFFICER,
        "department_name": "Electrical",
    },
    {
        "name": "Sanitation Officer",
        "email": "officer.sanitation@civiclens.gov",
        "password": "Officer@12345",
        "role": UserRole.DEPARTMENT_OFFICER,
        "department_name": "Sanitation",
    },
    {
        "name": "Water Officer",
        "email": "officer.water@civiclens.gov",
        "password": "Officer@12345",
        "role": UserRole.DEPARTMENT_OFFICER,
        "department_name": "Water & Drainage",
    },
    {
        "name": "Public Works Officer",
        "email": "officer.publicworks@civiclens.gov",
        "password": "Officer@12345",
        "role": UserRole.DEPARTMENT_OFFICER,
        "department_name": "Public Works",
    },
]


def seed_departments() -> None:
    db = SessionLocal()
    try:
        for dept in DEPARTMENTS:
            exists = db.query(Department).filter(Department.name == dept["name"]).first()
            if exists:
                print(f"Skipping (already exists): {dept['name']}")
                continue
            db.add(Department(**dept))
            print(f"Created department: {dept['name']}")
        db.commit()
    finally:
        db.close()


def seed_users() -> None:
    db = SessionLocal()
    try:
        for demo in DEMO_USERS:
            exists = db.query(User).filter(User.email == demo["email"]).first()
            if exists:
                print(f"Skipping (already exists): {demo['email']}")
                continue

            department_id = None
            if demo["department_name"]:
                dept = db.query(Department).filter(Department.name == demo["department_name"]).first()
                department_id = dept.id if dept else None

            db.add(
                User(
                    name=demo["name"],
                    email=demo["email"],
                    password_hash=hash_password(demo["password"]),
                    role=demo["role"],
                    department_id=department_id,
                )
            )
            print(f"Created user: {demo['email']} ({demo['role'].value})")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_departments()
    seed_users()
