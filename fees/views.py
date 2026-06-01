from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
import uuid
from .models import StudentFee, FeePayment
from students.models import Student
from accounts.models import AcademicYear


@login_required
def fee_list(request):
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    active_year = AcademicYear.objects.filter(is_active=True).first()

    fees = StudentFee.objects.select_related('student__section__group', 'academic_year')
    if active_year:
        fees = fees.filter(academic_year=active_year)
    if q:
        fees = fees.filter(
            Q(student__name__icontains=q) |
            Q(student__admission_number__icontains=q) |
            Q(student__mobile__icontains=q)
        )
    fees = list(fees)
    if status:
        fees = [f for f in fees if f.status.lower() == status]

    total_collected = sum(f.total_paid for f in fees)
    total_pending = sum(f.total_pending for f in fees)

    return render(request, 'fees/list.html', {
        'fees': fees, 'q': q, 'status': status,
        'active_year': active_year,
        'total_collected': total_collected,
        'total_pending': total_pending,
    })


@login_required
def fee_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    active_year = AcademicYear.objects.filter(is_active=True).first()
    student_fee, _ = StudentFee.objects.get_or_create(
        student=student, academic_year=active_year, defaults={'total_fee': 0}
    )
    payments = student_fee.payments.order_by('-payment_date')
    return render(request, 'fees/detail.html', {
        'student': student, 'student_fee': student_fee,
        'payments': payments, 'active_year': active_year,
    })


@login_required
def fee_assign(request, pk):
    student = get_object_or_404(Student, pk=pk)
    active_year = AcademicYear.objects.filter(is_active=True).first()
    student_fee, _ = StudentFee.objects.get_or_create(
        student=student, academic_year=active_year, defaults={'total_fee': 0}
    )
    if request.method == 'POST':
        student_fee.total_fee = request.POST.get('total_fee', 0)
        student_fee.installment1_due = request.POST.get('installment1_due', 0)
        student_fee.installment2_due = request.POST.get('installment2_due', 0)
        student_fee.installment3_due = request.POST.get('installment3_due', 0)
        student_fee.save()
        messages.success(request, 'Fee structure assigned successfully.')
        return redirect('fee_detail', pk=pk)
    return render(request, 'fees/assign.html', {
        'student': student, 'student_fee': student_fee, 'active_year': active_year,
    })


@login_required
def fee_collect(request, pk):
    student = get_object_or_404(Student, pk=pk)
    active_year = AcademicYear.objects.filter(is_active=True).first()
    student_fee, _ = StudentFee.objects.get_or_create(
        student=student, academic_year=active_year, defaults={'total_fee': 0}
    )
    if request.method == 'POST':
        installment = request.POST.get('installment')
        amount = float(request.POST.get('amount', 0))
        payment_mode = request.POST.get('payment_mode', 'cash')
        remarks = request.POST.get('remarks', '')
        receipt_number = 'RCP' + str(uuid.uuid4())[:8].upper()

        FeePayment.objects.create(
            student_fee=student_fee,
            installment=installment,
            amount=amount,
            payment_mode=payment_mode,
            receipt_number=receipt_number,
            collected_by=request.user.get_full_name() or request.user.username,
            remarks=remarks,
        )
        if installment == '1':
            student_fee.installment1_paid += amount
        elif installment == '2':
            student_fee.installment2_paid += amount
        elif installment == '3':
            student_fee.installment3_paid += amount
        student_fee.save()
        messages.success(request, f'Payment collected! Receipt No: {receipt_number}')
        return redirect('fee_detail', pk=pk)

    return render(request, 'fees/collect.html', {
        'student': student, 'student_fee': student_fee, 'active_year': active_year,
    })
