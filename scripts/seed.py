"""
Seed script: wipes all data and creates fresh dummy data.
Run from backend/ directory: python -m scripts.seed
"""
import asyncio
import random
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import engine, AsyncSessionLocal
from app.core.security import hash_password
from app.core.constants import PERFORMANCE_CATEGORIES, IDP_CATEGORIES
from app.models.company import Company
from app.models.user import User
from app.models.appraisal_cycle import AppraisalCycle
from app.models.appraisal_participant import AppraisalParticipant
from app.models.self_appraisal import SelfAppraisal
from app.models.performance_rating import PerformanceRating
from app.models.development_plan import DevelopmentPlan
from app.models.additional_remark import AdditionalRemark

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

        all_users = [admin, hr1, hr2] + employees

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

        teams = [
            "Platform Engineering", "Product Development", "Data Team",
            "Frontend Squad", "Backend Squad", "QA Team", "DevOps",
        ]
        contributions_pool = [
            "Led the migration of legacy services to microservices architecture.",
            "Implemented CI/CD pipelines reducing deployment time by 40%.",
            "Built real-time analytics dashboard for business stakeholders.",
            "Developed and shipped 3 major product features on schedule.",
            "Mentored 2 junior developers and conducted code review sessions.",
            "Optimized database queries resulting in 60% performance improvement.",
            "Created comprehensive API documentation for partner integrations.",
            "Designed and implemented event-driven notification system.",
        ]
        challenges_pool = [
            "Adapting to rapidly changing requirements mid-sprint.",
            "Balancing feature delivery with technical debt reduction.",
            "Cross-team coordination for shared platform components.",
            "Learning new technology stack while maintaining delivery pace.",
        ]
        objectives_pool = [
            "Complete AWS Solutions Architect certification by Q3.",
            "Improve system design skills through weekly practice.",
            "Lead at least one cross-functional initiative this half.",
            "Contribute to open-source projects in the domain.",
            "Develop expertise in distributed systems patterns.",
            "Improve presentation and stakeholder communication skills.",
        ]
        plan_pool = [
            "Enroll in online course, practice with hands-on labs.",
            "Attend weekly architecture review sessions, read DDIA.",
            "Volunteer for upcoming cross-team project, seek mentor.",
            "Allocate 2 hours weekly for OSS contributions.",
            "Study Kafka, Redis, and messaging patterns.",
            "Join Toastmasters, present in team demos monthly.",
        ]

        h1_participants = []
        for emp in employees[:30]:
            possible_leads = [e for e in employees if e.id != emp.id]
            lead = random.choice(possible_leads)
            assigned_hr = random.choice([hr1, hr2])

            p = AppraisalParticipant(
                cycle_id=cycle1.id,
                employee_id=emp.id,
                lead_id=lead.id,
                assigned_hr_id=assigned_hr.id,
                status="completed",
                meeting_time=datetime(2025, 6, random.randint(1, 28),
                                      random.randint(9, 17), 0, tzinfo=timezone.utc),
            )
            session.add(p)
            h1_participants.append((p, emp, lead))

        await session.flush()

        for p, emp, lead in h1_participants:
            sa = SelfAppraisal(
                participant_id=p.id,
                team_worked_in=random.choice(teams),
                contributions=random.choice(contributions_pool),
                challenges=random.choice(challenges_pool),
                skills_improved="Python, FastAPI, System Design, Testing",
                feedback_acted_on="Improved code review turnaround and documentation quality.",
                additional_responsibilities="Conducted technical interviews, maintained CI pipelines.",
                future_goals="Grow into a senior/lead role, mentor new joiners.",
                submitted_at=datetime(2025, 5, random.randint(1, 15), tzinfo=timezone.utc),
            )
            session.add(sa)

            for category, items in PERFORMANCE_CATEGORIES.items():
                for item in items:
                    rating = PerformanceRating(
                        participant_id=p.id,
                        category=category,
                        item=item,
                        rating=random.randint(4, 9),
                        strengths="Demonstrates consistent quality and initiative." if random.random() > 0.5 else None,
                        improvement_needs="Could improve on time management." if random.random() > 0.7 else None,
                        submitted_at=datetime(2025, 5, random.randint(16, 28), tzinfo=timezone.utc),
                    )
                    session.add(rating)

            for cat in IDP_CATEGORIES:
                dp = DevelopmentPlan(
                    participant_id=p.id,
                    category=cat,
                    individual_objectives=random.choice(objectives_pool),
                    development_plan=random.choice(plan_pool),
                    submitted_at=datetime(2025, 6, random.randint(1, 28), tzinfo=timezone.utc),
                )
                session.add(dp)

            remark = AdditionalRemark(
                participant_id=p.id,
                appraisee_remarks="Great cycle, learned a lot from the team.",
                appraiser_remarks=f"{emp.full_name} showed strong growth this half.",
                special_mentions="Recognized for going above and beyond during production incident." if random.random() > 0.6 else None,
                submitted_at=datetime(2025, 6, random.randint(1, 28), tzinfo=timezone.utc),
            )
            session.add(remark)

        for emp in employees[:40]:
            statuses = [
                "pending_self_appraisal",
                "self_appraisal_submitted",
                "lead_reviewing",
                "lead_reviewed",
                "meeting_scheduled",
            ]
            chosen_status = random.choice(statuses)
            possible_leads = [e for e in employees if e.id != emp.id]
            lead = random.choice(possible_leads) if chosen_status != "pending_self_appraisal" else None
            assigned_hr = random.choice([hr1, hr2]) if chosen_status == "meeting_scheduled" else None
            meeting_time = (
                datetime(2025, 12, random.randint(1, 28),
                         random.randint(9, 17), 0, tzinfo=timezone.utc)
                if chosen_status == "meeting_scheduled" else None
            )

            p = AppraisalParticipant(
                cycle_id=cycle2.id,
                employee_id=emp.id,
                lead_id=lead.id if lead else None,
                assigned_hr_id=assigned_hr.id if assigned_hr else None,
                status=chosen_status,
                meeting_time=meeting_time,
            )
            session.add(p)

        await session.commit()
        print(f"Created 2 cycles with participants and full appraisal data for H1.")
        print()
        print("=== Login credentials (password: mmmm) ===")
        print("Admin:    admin1 / mmmm  (company: KV Technologies)")
        print("HR:       hr1 / mmmm")
        print("HR:       hr2 / mmmm")
        print("Employee: any employee username / mmmm")
        print(f"          (e.g. {employees[0].username})")


if __name__ == "__main__":
    asyncio.run(seed())
