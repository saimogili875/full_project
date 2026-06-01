from django.db import models
from students.models import Student
from accounts.models import AcademicYear


class FeeStructure(models.Model):
    FEE_TYPES = [
        ('admission', 'Admission Fee'),
        ('tuition', 'Tuition Fee'),
        ('bus', 'Bus Fee'),
        ('hostel', 'Hostel Fee'),
        ('exam', 'Exam Fee'),
        ('other', 'Other Fee'),
    ]
    fee_type = models.CharField(max_length=20, choices=FEE_TYPES)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.get_fee_type_display()} - {self.academic_year} - ₹{self.amount}"


class StudentFee(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='fees')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    total_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Installment amounts due
    installment1_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    installment2_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    installment3_due = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Installment amounts paid
    installment1_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    installment2_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    installment3_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ['student', 'academic_year']

    @property
    def total_paid(self):
        return self.installment1_paid + self.installment2_paid + self.installment3_paid

    @property
    def total_pending(self):
        return self.total_fee - self.total_paid

    @property
    def payment_percentage(self):
        if self.total_fee == 0:
            return 0
        return round((self.total_paid / self.total_fee) * 100, 1)

    @property
    def status(self):
        if self.total_paid >= self.total_fee:
            return 'Paid'
        elif self.total_paid > 0:
            return 'Partial'
        return 'Pending'

    def __str__(self):
        return f"{self.student.name} - {self.academic_year} - {self.status}"


class FeePayment(models.Model):
    INSTALLMENT_CHOICES = [('1', 'Installment 1'), ('2', 'Installment 2'), ('3', 'Installment 3')]
    PAYMENT_MODES = [('cash', 'Cash'), ('upi', 'UPI'), ('dd', 'DD'), ('cheque', 'Cheque')]

    student_fee = models.ForeignKey(StudentFee, on_delete=models.CASCADE, related_name='payments')
    installment = models.CharField(max_length=1, choices=INSTALLMENT_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_mode = models.CharField(max_length=10, choices=PAYMENT_MODES, default='cash')
    receipt_number = models.CharField(max_length=20, unique=True)
    collected_by = models.CharField(max_length=100, blank=True)
    remarks = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"Receipt #{self.receipt_number} - {self.student_fee.student.name} - ₹{self.amount}"
