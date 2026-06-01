from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Exam, Mark
from students.models import Student
from accounts.models import Section, AcademicYear

SUBJECTS = ['Telugu', 'English', 'Maths', 'Physics', 'Chemistry', 'Biology', 'Commerce', 'Economics', 'Civics', 'History']


@login_required
def exam_list(request):
    active_year = AcademicYear.objects.filter(is_active=True).first()
    exams = Exam.objects.filter(academic_year=active_year).order_by('-date') if active_year else []
    return render(request, 'marks/exam_list.html', {'exams': exams, 'active_year': active_year})


@login_required
def exam_add(request):
    active_year = AcademicYear.objects.filter(is_active=True).first()
    if request.method == 'POST':
        Exam.objects.create(
            exam_type=request.POST.get('exam_type'),
            academic_year=active_year,
            date=request.POST.get('date'),
            max_marks=request.POST.get('max_marks', 100),
        )
        messages.success(request, 'Exam created successfully.')
        return redirect('exam_list')
    return render(request, 'marks/exam_form.html', {
        'active_year': active_year, 'exam_types': Exam.EXAM_TYPES,
    })


@login_required
def marks_entry(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id)
    section_id = request.GET.get('section', '')
    sections = Section.objects.select_related('group').all()
    students = []
    rows = []
    selected_section = None

    if section_id:
        selected_section = get_object_or_404(Section, pk=section_id)
        students = list(Student.objects.filter(section=selected_section, is_active=True))
        existing = Mark.objects.filter(exam=exam, student__in=students)
        marks_map = {}
        for m in existing:
            marks_map.setdefault(m.student_id, {})[m.subject] = m.marks_obtained

        for student in students:
            s_marks = [marks_map.get(student.pk, {}).get(sub, '') for sub in SUBJECTS]
            rows.append({'student': student, 'marks': s_marks})

    if request.method == 'POST':
        sid = request.POST.get('section_id')
        sec = get_object_or_404(Section, pk=sid)
        stus = Student.objects.filter(section=sec, is_active=True)
        for student in stus:
            for subject in SUBJECTS:
                val = request.POST.get(f'mark_{student.pk}_{subject}', '').strip()
                if val:
                    Mark.objects.update_or_create(
                        student=student, exam=exam, subject=subject,
                        defaults={'marks_obtained': val, 'is_absent': False}
                    )
        messages.success(request, 'Marks saved successfully.')
        return redirect(f'/marks/exam/{exam_id}/entry/?section={sid}')

    return render(request, 'marks/entry.html', {
        'exam': exam, 'sections': sections, 'rows': rows,
        'selected_section': selected_section, 'section_id': section_id,
        'subjects': SUBJECTS,
    })


@login_required
def marks_report(request):
    section_id = request.GET.get('section', '')
    exam_id = request.GET.get('exam', '')
    sections = Section.objects.select_related('group').all()
    active_year = AcademicYear.objects.filter(is_active=True).first()
    exams = Exam.objects.filter(academic_year=active_year) if active_year else []
    report_data = []
    selected_section = None
    selected_exam = None
    subjects = []

    if section_id and exam_id:
        selected_section = get_object_or_404(Section, pk=section_id)
        selected_exam = get_object_or_404(Exam, pk=exam_id)
        students = Student.objects.filter(section=selected_section, is_active=True)
        marks = Mark.objects.filter(exam=selected_exam, student__in=students)
        subjects = sorted(list(marks.values_list('subject', flat=True).distinct()))
        marks_map = {}
        for m in marks:
            marks_map.setdefault(m.student_id, {})[m.subject] = m

        for student in students:
            s_marks = marks_map.get(student.pk, {})
            mark_list = [s_marks.get(sub) for sub in subjects]
            total = sum(float(m.marks_obtained) for m in s_marks.values() if m.marks_obtained and not m.is_absent)
            report_data.append({'student': student, 'mark_list': mark_list, 'total': total})

    return render(request, 'marks/report.html', {
        'sections': sections, 'exams': exams, 'report_data': report_data,
        'selected_section': selected_section, 'selected_exam': selected_exam,
        'section_id': section_id, 'exam_id': exam_id, 'subjects': subjects,
    })
