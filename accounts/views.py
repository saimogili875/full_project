from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count, Q
from .models import User, Group, Section, AcademicYear
from .forms import LoginForm, UserForm, GroupForm, SectionForm, AcademicYearForm
from students.models import Student
from fees.models import FeePayment, StudentFee
from attendance.models import Attendance


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request,
                            username=form.cleaned_data['username'],
                            password=form.cleaned_data['password'])
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    today = timezone.localdate()
    active_year = AcademicYear.objects.filter(is_active=True).first()

    students_qs = Student.objects.filter(is_active=True)
    total_students = students_qs.count()
    year1_students = students_qs.filter(section__year='1').count()
    year2_students = students_qs.filter(section__year='2').count()

    today_att = Attendance.objects.filter(date=today)
    today_present = today_att.filter(status='P').count()
    today_absent = today_att.filter(status='A').count()

    today_payments = FeePayment.objects.filter(payment_date__date=today)
    today_fee_collection = today_payments.aggregate(total=Sum('amount'))['total'] or 0
    last_24_payments = FeePayment.objects.order_by('-payment_date')[:24]

    total_fees = StudentFee.objects.aggregate(t=Sum('total_fee'))['t'] or 0
    total_paid = StudentFee.objects.aggregate(t=Sum('installment1_paid') + Sum('installment2_paid') + Sum('installment3_paid'))['t'] or 0
    pending_fees = total_fees - total_paid

    recent_students = Student.objects.order_by('-date_of_admission')[:10]

    context = {
        'total_students': total_students,
        'year1_students': year1_students,
        'year2_students': year2_students,
        'today_present': today_present,
        'today_absent': today_absent,
        'today_fee_collection': today_fee_collection,
        'pending_fees': pending_fees,
        'last_24_payments': last_24_payments,
        'recent_students': recent_students,
        'active_year': active_year,
        'today': today,
    }
    return render(request, 'accounts/dashboard.html', context)


# ── Academic Structure ──────────────────────────────────────────────────────

@login_required
def group_list(request):
    groups = Group.objects.prefetch_related('sections').all()
    return render(request, 'accounts/groups.html', {'groups': groups})


@login_required
def group_add(request):
    form = GroupForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Group added.')
        return redirect('group_list')
    return render(request, 'accounts/group_form.html', {'form': form, 'title': 'Add Group'})


@login_required
def group_edit(request, pk):
    obj = get_object_or_404(Group, pk=pk)
    form = GroupForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Group updated.')
        return redirect('group_list')
    return render(request, 'accounts/group_form.html', {'form': form, 'title': 'Edit Group'})


@login_required
def group_delete(request, pk):
    get_object_or_404(Group, pk=pk).delete()
    messages.success(request, 'Group deleted.')
    return redirect('group_list')


@login_required
def section_add(request):
    form = SectionForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Section added.')
        return redirect('group_list')
    return render(request, 'accounts/section_form.html', {'form': form, 'title': 'Add Section'})


@login_required
def section_edit(request, pk):
    obj = get_object_or_404(Section, pk=pk)
    form = SectionForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'Section updated.')
        return redirect('group_list')
    return render(request, 'accounts/section_form.html', {'form': form, 'title': 'Edit Section'})


@login_required
def section_delete(request, pk):
    get_object_or_404(Section, pk=pk).delete()
    messages.success(request, 'Section deleted.')
    return redirect('group_list')


# ── Accounts Users ──────────────────────────────────────────────────────────

@login_required
def user_list(request):
    if not request.user.is_admin():
        return redirect('dashboard')
    users = User.objects.exclude(role='admin').order_by('role', 'username')
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
def user_add(request):
    if not request.user.is_admin():
        return redirect('dashboard')
    form = UserForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, 'User created.')
        return redirect('user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Add User'})


@login_required
def user_edit(request, pk):
    if not request.user.is_admin():
        return redirect('dashboard')
    obj = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, 'User updated.')
        return redirect('user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Edit User'})


@login_required
def user_toggle(request, pk):
    if not request.user.is_admin():
        return redirect('dashboard')
    obj = get_object_or_404(User, pk=pk)
    obj.is_active = not obj.is_active
    obj.save()
    messages.success(request, f"User {'enabled' if obj.is_active else 'disabled'}.")
    return redirect('user_list')


@login_required
def user_reset_password(request, pk):
    if not request.user.is_admin():
        return redirect('dashboard')
    obj = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        new_pass = request.POST.get('password')
        obj.set_password(new_pass)
        obj.save()
        messages.success(request, 'Password reset successfully.')
        return redirect('user_list')
    return render(request, 'accounts/reset_password.html', {'obj': obj})
