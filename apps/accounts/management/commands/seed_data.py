"""
Management command: python manage.py seed_data
Seeds demo users, departments, programs, terms, courses, and sections.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, time, timedelta


class Command(BaseCommand):
    help = 'Seed initial demo data for the SRS system'

    def handle(self, *args, **options):
        from apps.accounts.models import User
        from apps.students.models import Department, Program, StudentProfile, EmergencyContact
        from apps.courses.models import Term, Course, Section, Classroom

        self.stdout.write('Seeding departments...')
        dept_cs, _  = Department.objects.get_or_create(code='CS',  defaults={'name': 'Computer Science'})
        dept_eng, _ = Department.objects.get_or_create(code='ENG', defaults={'name': 'Engineering'})
        dept_bus, _ = Department.objects.get_or_create(code='BUS', defaults={'name': 'Business Administration'})

        self.stdout.write('Seeding programs...')
        prog_cs, _  = Program.objects.get_or_create(code='BSc-CS',  defaults={'name': 'B.Sc. Computer Science', 'department': dept_cs, 'duration_years': 4})
        prog_se, _  = Program.objects.get_or_create(code='BSc-SE',  defaults={'name': 'B.Sc. Software Engineering', 'department': dept_cs, 'duration_years': 4})
        prog_bus, _ = Program.objects.get_or_create(code='BBA',     defaults={'name': 'Bachelor of Business Administration', 'department': dept_bus, 'duration_years': 3})

        self.stdout.write('Seeding users...')
        admin, created = User.objects.get_or_create(email='admin@srs.edu', defaults={
            'username': 'admin', 'first_name': 'System', 'last_name': 'Administrator',
            'role': User.Role.ADMIN, 'is_staff': True, 'is_superuser': True,
        })
        if created:
            admin.set_password('Admin@1234')
            admin.save()

        reg, created = User.objects.get_or_create(email='registrar@srs.edu', defaults={
            'username': 'registrar', 'first_name': 'Marta', 'last_name': 'Teklu',
            'role': User.Role.REGISTRAR,
        })
        if created:
            reg.set_password('Registrar@1234')
            reg.save()

        instr, created = User.objects.get_or_create(email='instructor@srs.edu', defaults={
            'username': 'dr_abebe', 'first_name': 'Abebe', 'last_name': 'Girma',
            'role': User.Role.INSTRUCTOR,
        })
        if created:
            instr.set_password('Instructor@1234')
            instr.save()

        student_user, created = User.objects.get_or_create(email='student@srs.edu', defaults={
            'username': 'stu001', 'first_name': 'Selam', 'last_name': 'Haile',
            'role': User.Role.STUDENT,
        })
        if created:
            student_user.set_password('Student@1234')
            student_user.save()

        profile, _ = StudentProfile.objects.get_or_create(user=student_user, defaults={
            'student_id': 'STU2024001',
            'program': prog_cs,
            'department': dept_cs,
            'level': '1',
            'enrollment_status': 'active',
            'phone_number': '+251911000001',
            'city': 'Addis Ababa',
        })
        if not profile.emergency_contacts.exists():
            EmergencyContact.objects.create(
                student=profile, full_name='Haile Tesfaye',
                relationship='Father', phone='+251911999999'
            )

        self.stdout.write('Seeding classrooms...')
        room_a, _ = Classroom.objects.get_or_create(name='101', defaults={'building': 'Block A', 'capacity': 50})
        room_b, _ = Classroom.objects.get_or_create(name='202', defaults={'building': 'Block B', 'capacity': 35})
        room_lab, _ = Classroom.objects.get_or_create(name='Lab 1', defaults={'building': 'ICT Block', 'capacity': 30})

        self.stdout.write('Seeding term...')
        now = timezone.now()
        term, _ = Term.objects.get_or_create(code='2026-S1', defaults={
            'name': 'Semester 1 – 2026/27',
            'start_date': date(2026, 9, 1),
            'end_date': date(2027, 1, 31),
            'reg_start': now - timedelta(days=5),
            'reg_end': now + timedelta(days=30),
            'status': 'active',
        })

        self.stdout.write('Seeding courses...')
        c_prog, _ = Course.objects.get_or_create(code='CS101', defaults={
            'title': 'Introduction to Programming', 'credit_hours': 3,
            'department': dept_cs, 'description': 'Fundamentals of programming using Python.',
        })
        c_ds, _ = Course.objects.get_or_create(code='CS102', defaults={
            'title': 'Data Structures', 'credit_hours': 3,
            'department': dept_cs, 'description': 'Arrays, linked lists, trees, graphs.',
        })
        c_ds.prerequisites.set([c_prog])

        c_algo, _ = Course.objects.get_or_create(code='CS201', defaults={
            'title': 'Algorithms', 'credit_hours': 3,
            'department': dept_cs, 'description': 'Algorithm design and analysis.',
        })
        c_algo.prerequisites.set([c_ds])

        c_db, _ = Course.objects.get_or_create(code='CS301', defaults={
            'title': 'Database Systems', 'credit_hours': 3,
            'department': dept_cs, 'description': 'Relational databases, SQL, transactions.',
        })
        c_db.prerequisites.set([c_algo])

        c_math, _ = Course.objects.get_or_create(code='MATH101', defaults={
            'title': 'Calculus I', 'credit_hours': 4,
            'department': dept_eng, 'description': 'Limits, derivatives, integrals.',
        })

        self.stdout.write('Seeding sections...')
        Section.objects.get_or_create(course=c_prog, term=term, section_code='A', defaults={
            'instructor': instr, 'classroom': room_a, 'max_capacity': 45,
            'day_of_week': 1, 'start_time': time(8, 0), 'end_time': time(9, 30),
        })
        Section.objects.get_or_create(course=c_prog, term=term, section_code='B', defaults={
            'instructor': instr, 'classroom': room_b, 'max_capacity': 35,
            'day_of_week': 3, 'start_time': time(10, 0), 'end_time': time(11, 30),
        })
        Section.objects.get_or_create(course=c_ds, term=term, section_code='A', defaults={
            'instructor': instr, 'classroom': room_lab, 'max_capacity': 30,
            'day_of_week': 2, 'start_time': time(13, 0), 'end_time': time(14, 30),
        })
        Section.objects.get_or_create(course=c_math, term=term, section_code='A', defaults={
            'classroom': room_a, 'max_capacity': 50,
            'day_of_week': 4, 'start_time': time(8, 0), 'end_time': time(9, 30),
        })

        self.stdout.write(self.style.SUCCESS(
            '\n✅ Demo data seeded successfully!\n'
            '   Admin:      admin@srs.edu      / Admin@1234\n'
            '   Registrar:  registrar@srs.edu  / Registrar@1234\n'
            '   Instructor: instructor@srs.edu / Instructor@1234\n'
            '   Student:    student@srs.edu    / Student@1234\n'
        ))
