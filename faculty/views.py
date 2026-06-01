from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Faculty, FacultyAttendance
from accounts.models import User
from django.utils import timezone


@login_required
def faculty_list(request):
    faculty = Faculty.objects.select_related('user').filter(is_active=True)
    return render(request, 'faculty/list.html', {'faculty': faculty})


@login_required
def faculty_add(request):
    users = User.objects.filter(role='faculty').exclude(faculty_profile__isnull=False)
    if request.method == 'POST':
        user_id = request.POST.get('user')
        user = get_object_or_404(User, pk=user_id)
        Faculty.objects.create(
            user=user,
            employee_id=request.POST.get('employee_id'),
            name=request.POST.get('name'),
            subject=request.POST.get('subject'),
            phone=request.POST.get('phone'),
            email=request.POST.get('email'),
            address=request.POST.get('address', ''),
            date_of_joining=request.POST.get('date_of_joining'),
        )
        messages.success(request, 'Faculty added.')
        return redirect('faculty_list')
    return render(request, 'faculty/form.html', {'users': users, 'title': 'Add Faculty'})


@login_required
def faculty_edit(request, pk):
    obj = get_object_or_404(Faculty, pk=pk)
    if request.method == 'POST':
        obj.name = request.POST.get('name')
        obj.subject = request.POST.get('subject')
        obj.phone = request.POST.get('phone')
        obj.email = request.POST.get('email')
        obj.address = request.POST.get('address', '')
        obj.save()
        messages.success(request, 'Faculty updated.')
        return redirect('faculty_list')
    return render(request, 'faculty/form.html', {'obj': obj, 'title': 'Edit Faculty'})


@login_required
def faculty_delete(request, pk):
    obj = get_object_or_404(Faculty, pk=pk)
    obj.is_active = False
    obj.save()
    messages.success(request, 'Faculty removed.')
    return redirect('faculty_list')


@login_required
def faculty_attendance(request):
    today = timezone.localdate()
    date_str = request.GET.get('date', str(today))
    from datetime import date
    try:
        selected_date = date.fromisoformat(date_str)
    except Exception:
        selected_date = today

    faculty_list = Faculty.objects.filter(is_active=True)
    existing = FacultyAttendance.objects.filter(date=selected_date)
    att_map = {a.faculty_id: a.status for a in existing}

    if request.method == 'POST':
        date_str = request.POST.get('date')
        selected_date = date.fromisoformat(date_str)
        for f in faculty_list:
            status = request.POST.get(f'status_{f.pk}', 'A')
            FacultyAttendance.objects.update_or_create(
                faculty=f, date=selected_date,
                defaults={'status': status}
            )
        messages.success(request, f'Faculty attendance saved for {selected_date}.')
        return redirect(f'/faculty/attendance/?date={date_str}')

    return render(request, 'faculty/attendance.html', {
        'faculty_list': faculty_list, 'att_map': att_map,
        'selected_date': selected_date, 'today': today,
    })
