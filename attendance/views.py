from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Attendance
from students.models import Student
from accounts.models import Section


@login_required
def attendance_list(request):
    today = timezone.localdate()
    date_str = request.GET.get('date', str(today))
    section_id = request.GET.get('section', '')
    try:
        from datetime import date
        selected_date = date.fromisoformat(date_str)
    except Exception:
        selected_date = today

    sections = Section.objects.select_related('group').all()
    students = []
    attendance_map = {}
    selected_section = None
    stats = {}

    if section_id:
        selected_section = get_object_or_404(Section, pk=section_id)
        students = Student.objects.filter(section=selected_section, is_active=True)
        existing = Attendance.objects.filter(student__in=students, date=selected_date)
        attendance_map = {a.student_id: a.status for a in existing}
        stats['present'] = sum(1 for s in students if attendance_map.get(s.pk) == 'P')
        stats['absent'] = sum(1 for s in students if attendance_map.get(s.pk) == 'A')
        stats['late'] = sum(1 for s in students if attendance_map.get(s.pk) == 'L')
        stats['not_marked'] = sum(1 for s in students if s.pk not in attendance_map)

    return render(request, 'attendance/list.html', {
        'sections': sections, 'students': students,
        'attendance_map': attendance_map, 'selected_date': selected_date,
        'selected_section': selected_section, 'section_id': section_id,
        'stats': stats, 'today': today,
    })


@login_required
def attendance_mark(request):
    if request.method == 'POST':
        section_id = request.POST.get('section_id')
        date_str = request.POST.get('date')
        section = get_object_or_404(Section, pk=section_id)
        students = Student.objects.filter(section=section, is_active=True)
        from datetime import date
        selected_date = date.fromisoformat(date_str)
        for student in students:
            status = request.POST.get(f'status_{student.pk}', 'A')
            remarks = request.POST.get(f'remarks_{student.pk}', '')
            Attendance.objects.update_or_create(
                student=student, date=selected_date,
                defaults={'status': status, 'section': section, 'remarks': remarks}
            )
        messages.success(request, f'Attendance saved for {section} on {selected_date}.')
        return redirect(f'/attendance/?date={date_str}&section={section_id}')
    return redirect('attendance_list')


@login_required
def attendance_report(request):
    section_id = request.GET.get('section', '')
    month = request.GET.get('month', str(timezone.localdate().month))
    year_val = request.GET.get('year', str(timezone.localdate().year))
    sections = Section.objects.select_related('group').all()
    report_data = []
    selected_section = None

    if section_id:
        selected_section = get_object_or_404(Section, pk=section_id)
        students = Student.objects.filter(section=selected_section, is_active=True)
        records = Attendance.objects.filter(student__in=students, date__month=month, date__year=year_val)
        att_map = {}
        for r in records:
            att_map.setdefault(r.student_id, {})[r.date] = r.status
        for student in students:
            s_rec = att_map.get(student.pk, {})
            present = sum(1 for v in s_rec.values() if v == 'P')
            absent = sum(1 for v in s_rec.values() if v == 'A')
            late = sum(1 for v in s_rec.values() if v == 'L')
            total = present + absent + late
            pct = round((present / total * 100), 1) if total > 0 else 0
            report_data.append({'student': student, 'present': present, 'absent': absent, 'late': late, 'total': total, 'percentage': pct})

    return render(request, 'attendance/report.html', {
        'sections': sections, 'report_data': report_data,
        'selected_section': selected_section, 'section_id': section_id,
        'month': month, 'year': year_val,
        'months': [(str(i), m) for i, m in enumerate(['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], 1)],
        'years': [str(y) for y in range(2023, 2028)],
    })
