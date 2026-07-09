"""
Seed script: wipes all data and creates fresh dummy data.
Run from backend/ directory: python -m scripts.seed
"""
import asyncio
import random
from datetime import date, timedelta

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import engine, AsyncSessionLocal
from app.core.security import hash_password
from app.models.company import Company
from app.models.user import User
from app.models.appraisal_cycle import AppraisalCycle
from app.models.appraisal_participant import AppraisalParticipant

DESIGNATIONS = [
    "Software Engineer", "Senior Software Engineer", "Staff Engineer",
    "Frontend Developer", "Backend Developer", "Full Stack Developer",
    "QA Engineer", "Senior QA Engineer", "DevOps Engineer",
    "Data Analyst", "Data Engineer", "Product Manager",
    "UI/UX Designer", "Technical Lead", "Engineering Manager",
]

SKILLSETS = [
    "Python, FastAPI, PostgreSQL",
    "React, TypeScript, Node.js",
    "Java, Spring Boot, Kafka",
    "Go, Kubernetes, Docker",
    "Python, Machine Learning, TensorFlow",
    "React, Next.js, GraphQL",
    "AWS, Terraform, CI/CD",
    "Flutter, Dart, Firebase",
    "Rust, WebAssembly, Systems",
    "SQL, Tableau, Analytics",
]

FIRST_NAMES = [
    "Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai", "Reyansh",
    "Ayaan", "Krishna", "Ishaan", "Rohan", "Rahul", "Amit", "Karan",
    "Nikhil", "Pranav", "Varun", "Sahil", "Dhruv", "Manish",
    "Ananya", "Diya", "Myra", "Sara", "Priya", "Neha", "Kavya",
    "Isha", "Riya", "Pooja", "Sneha", "Tanvi", "Meera", "Aisha",
    "Zara", "Nisha", "Anjali", "Divya", "Shreya", "Simran",
    "Vikram", "Deepak", "Suresh", "Rajesh", "Manoj", "Harsh",
    "Kunal", "Gaurav", "Abhishek", "Siddharth", "Akash", "Naveen",
]

LAST_NAMES = [
    "Sharma", "Patel", "Gupta", "Singh", "Kumar", "Reddy",
    "Nair", "Iyer", "Menon", "Joshi", "Desai", "Mehta",
    "Verma", "Chauhan", "Thakur", "Rao", "Pillai", "Bhat",
    "Agarwal", "Mishra", "Pandey", "Saxena", "Bansal", "Kapoor",
]

PASSWORD = hash_password("mmmm")


async def wipe_all(session: AsyncSession):
    """Delete all rows from every table (development seeding only)."""
    await session.execute(text("DELETE FROM additional_remarks"))
    await session.execute(text("DELETE FROM development_plans"))
    await session.execute(text("DELETE FROM performance_ratings"))
    await session.execute(text("DELETE FROM self_appraisals"))
    await session.execute(text("DELETE FROM appraisal_participants"))
    await session.execute(text("DELETE FROM appraisal_cycles"))
    await session.execute(text("DELETE FROM users"))
    await session.execute(text("DELETE FROM companies"))
    await session.commit()
    print("Wiped all data.")


async def seed():
    """Reset database and insert demo company, users, and appraisal cycles."""
    async with AsyncSessionLocal() as session:
        await wipe_all(session)

        company = Company(name="KV Technologies")
        session.add(company)
        await session.flush()
        await session.refresh(company)
        print(f"Company: {company.name} ({company.id})")

        admin = User(
            company_id=company.id,
            employee_id="E-001",
            username="admin1",
            password_hash=PASSWORD,
            full_name="Rajesh Kumar",
            designation="CEO",
            role="admin",
            date_of_joining=date(2020, 1, 15),
            skillset="Leadership, Strategy",
        )
        session.add(admin)

        hr1 = User(
            company_id=company.id,
            employee_id="E-002",
            username="hr1",
            password_hash=PASSWORD,
            full_name="Priya Sharma",
            designation="HR Manager",
            role="hr",
            date_of_joining=date(2021, 3, 1),
            skillset="People Ops, Recruiting",
        )
        session.add(hr1)

        hr2 = User(
            company_id=company.id,
            employee_id="E-003",
            username="hr2",
            password_hash=PASSWORD,
            full_name="Neha Gupta",
            designation="HR Executive",
            role="hr",
            date_of_joining=date(2022, 6, 10),
            skillset="Onboarding, Compliance",
        )
        session.add(hr2)

        employees = []
        used_names = set()
        for i in range(50):
            while True:
                first = random.choice(FIRST_NAMES)
                last = random.choice(LAST_NAMES)
                full_name = f"{first} {last}"
                if full_name not in used_names:
                    used_names.add(full_name)
                    break

            username = f"{first.lower()}.{last.lower()}"
            emp_id = f"E-{i + 4:03d}"
            doj = date(2021, 1, 1) + timedelta(days=random.randint(0, 1200))

            emp = User(
                company_id=company.id,
                employee_id=emp_id,
                username=username,
                password_hash=PASSWORD,
                full_name=full_name,
                designation=random.choice(DESIGNATIONS),
                role="employee",
                date_of_joining=doj,
                skillset=random.choice(SKILLSETS),
            )
            session.add(emp)
            employees.append(emp)

        await session.flush()
        print(f"Created admin1, hr1, hr2, and {len(employees)} employees.")

        # Create two appraisal cycles
        cycle1 = AppraisalCycle(
            company_id=company.id,
            name="H1 2025 Appraisal",
            period_from=date(2025, 1, 1),
            period_to=date(2025, 6, 30),
            status="completed",
            created_by=hr1.id,
        )
        session.add(cycle1)

        cycle2 = AppraisalCycle(
            company_id=company.id,
            name="H2 2025 Appraisal",
            period_from=date(2025, 7, 1),
            period_to=date(2025, 12, 31),
            status="active",
            created_by=hr1.id,
        )
        session.add(cycle2)
        await session.flush()

        # Add some employees to cycles
        for emp in employees[:30]:
            p = AppraisalParticipant(
                cycle_id=cycle1.id,
                employee_id=emp.id,
                status="completed",
            )
            session.add(p)

        for emp in employees[:40]:
            statuses = [
                "pending_self_appraisal",
                "self_appraisal_submitted",
                "lead_reviewing",
                "lead_reviewed",
                "meeting_scheduled",
            ]
            p = AppraisalParticipant(
                cycle_id=cycle2.id,
                employee_id=emp.id,
                status=random.choice(statuses),
            )
            session.add(p)

        await session.commit()
        print(f"Created 2 cycles with participants.")
        print()
        print("=== Login credentials (password: mmmm) ===")
        print("Admin:    admin1 / mmmm  (company: KV Technologies)")
        print("HR:       hr1 / mmmm")
        print("HR:       hr2 / mmmm")
        print("Employee: any employee username / mmmm")
        print(f"          (e.g. {employees[0].username})")


if __name__ == "__main__":
    asyncio.run(seed())
