from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.utils import timezone
from students.models import Student
from fees.models import StudentFee, FeePayment
from attendance.models import Attendance
from accounts.models import AcademicYear, Section


@login_required
def reports_home(request):
    active_year = AcademicYear.objects.filter(is_active=True).first()
    today = timezone.localdate()

    total_students = Student.objects.filter(is_active=True).count()
    total_fees = StudentFee.objects.aggregate(t=Sum('total_fee'))['t'] or 0
    total_paid = StudentFee.objects.aggregate(
        t=Sum('installment1_paid') + Sum('installment2_paid') + Sum('installment3_paid'))['t'] or 0
    total_pending = total_fees - total_paid

    month_payments = FeePayment.objects.filter(
        payment_date__month=today.month,
        payment_date__year=today.year
    ).aggregate(t=Sum('amount'))['t'] or 0

    today_present = Attendance.objects.filter(date=today, status='P').count()
    today_absent = Attendance.objects.filter(date=today, status='A').count()

    section_data = []
    for section in Section.objects.select_related('group').all():
        count = Student.objects.filter(section=section, is_active=True).count()
        section_data.append({'section': section, 'count': count})

    return render(request, 'reports/home.html', {
        'active_year': active_year,
        'total_students': total_students,
        'total_fees': total_fees,
        'total_paid': total_paid,
        'total_pending': total_pending,
        'month_payments': month_payments,
        'today_present': today_present,
        'today_absent': today_absent,
        'section_data': section_data,
        'today': today,
    })
