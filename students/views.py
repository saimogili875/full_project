from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
import openpyxl
from openpyxl.utils import get_column_letter
from .models import Student
from .forms import StudentForm, StudentSearchForm
from accounts.models import Section, AcademicYear


@login_required
def student_list(request):
    students = Student.objects.filter(is_active=True).select_related('section__group')
    group = request.GET.get('group')
    year = request.GET.get('year')
    section = request.GET.get('section')
    q = request.GET.get('q')

    if group:
        students = students.filter(section__group_id=group)
    if year:
        students = students.filter(section__year=year)
    if section:
        students = students.filter(section_id=section)
    if q:
        students = students.filter(
            Q(name__icontains=q) | Q(admission_number__icontains=q) |
            Q(hall_ticket_number__icontains=q) | Q(mobile__icontains=q) |
            Q(aadhaar__icontains=q)
        )

    from accounts.models import Group
    context = {
        'students': students,
        'groups': Group.objects.all(),
        'sections': Section.objects.all(),
        'total': students.count(),
    }
    return render(request, 'students/list.html', context)


@login_required
def student_add(request):
    form = StudentForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student added successfully.')
        return redirect('student_list')
    return render(request, 'students/form.html', {'form': form, 'title': 'Add Student'})


@login_required
def student_edit(request, pk):
    obj = get_object_or_404(Student, pk=pk)
    form = StudentForm(request.POST or None, request.FILES or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Student updated.')
        return redirect('student_list')
    return render(request, 'students/form.html', {'form': form, 'title': 'Edit Student', 'student': obj})


@login_required
def student_delete(request, pk):
    obj = get_object_or_404(Student, pk=pk)
    obj.is_active = False
    obj.save()
    messages.success(request, 'Student removed.')
    return redirect('student_list')


@login_required
def student_profile(request, pk):
    student = get_object_or_404(Student, pk=pk)
    attendance = student.attendance_records.order_by('-date')[:30]
    marks = student.marks.select_related('exam').order_by('-exam__date')
    fees = student.fees.prefetch_related('payments').first()
    return render(request, 'students/profile.html', {
        'student': student,
        'attendance': attendance,
        'marks': marks,
        'fees': fees,
    })


@login_required
def student_transfer(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        section_id = request.POST.get('section')
        student.section = get_object_or_404(Section, pk=section_id)
        student.save()
        messages.success(request, f'{student.name} transferred successfully.')
        return redirect('student_profile', pk=pk)
    sections = Section.objects.all()
    return render(request, 'students/transfer.html', {'student': student, 'sections': sections})


@login_required
def student_promote(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        if student.section and student.section.year == '1':
            year2_section = Section.objects.filter(
                group=student.section.group, year='2', name=student.section.name
            ).first()
            if year2_section:
                student.section = year2_section
                student.save()
                messages.success(request, f'{student.name} promoted to 2nd Year.')
            else:
                messages.error(request, 'No matching 2nd year section found.')
        else:
            messages.warning(request, 'Student is already in 2nd year.')
        return redirect('student_profile', pk=pk)
    return render(request, 'students/promote.html', {'student': student})


@login_required
def student_export_excel(request):
    students = Student.objects.filter(is_active=True).select_related('section__group')
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Students"
    headers = ['Admission No', 'Hall Ticket', 'Name', 'Father Name', 'Mother Name',
               'Mobile', 'Aadhaar', 'Group', 'Year', 'Section', 'Address']
    for i, h in enumerate(headers, 1):
        ws.cell(1, i, h)
    for row, s in enumerate(students, 2):
        ws.cell(row, 1, s.admission_number)
        ws.cell(row, 2, s.hall_ticket_number)
        ws.cell(row, 3, s.name)
        ws.cell(row, 4, s.father_name)
        ws.cell(row, 5, s.mother_name)
        ws.cell(row, 6, s.mobile)
        ws.cell(row, 7, s.aadhaar)
        ws.cell(row, 8, s.section.group.name if s.section else '')
        ws.cell(row, 9, s.section.get_year_display() if s.section else '')
        ws.cell(row, 10, s.section.name if s.section else '')
        ws.cell(row, 11, s.address)

    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=students.xlsx'
    wb.save(response)
    return response


@login_required
def student_import_excel(request):
    if request.method == 'POST' and request.FILES.get('file'):
        wb = openpyxl.load_workbook(request.FILES['file'])
        ws = wb.active
        created = 0
        errors = []
        for row in ws.iter_rows(min_row=2, values_only=True):
            try:
                adm_no, hall, name, father, mother, mobile, aadhaar, group_code, year, sec_name, address = row[:11]
                if not adm_no or not name:
                    continue
                from accounts.models import Group
                group = Group.objects.filter(code=group_code).first()
                section = Section.objects.filter(group=group, year=str(year)[0], name=sec_name).first() if group else None
                Student.objects.update_or_create(
                    admission_number=str(adm_no),
                    defaults=dict(
                        hall_ticket_number=str(hall or ''),
                        name=str(name), father_name=str(father or ''),
                        mother_name=str(mother or ''), mobile=str(mobile or ''),
                        aadhaar=str(aadhaar or ''), address=str(address or ''),
                        section=section,
                    )
                )
                created += 1
            except Exception as e:
                errors.append(str(e))
        messages.success(request, f'{created} students imported.')
        if errors:
            messages.warning(request, f'{len(errors)} rows had errors.')
        return redirect('student_list')
    return render(request, 'students/import.html')
