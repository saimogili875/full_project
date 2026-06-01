from django.db import models
from students.models import Student
from accounts.models import AcademicYear


class Exam(models.Model):
    EXAM_TYPES = [
        ('unit1', 'Unit Test 1'),
        ('unit2', 'Unit Test 2'),
        ('quarterly', 'Quarterly Exam'),
        ('halfyearly', 'Half-Yearly Exam'),
        ('prefinal', 'Pre-Final Exam'),
        ('final', 'Final Exam'),
    ]
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPES)
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    date = models.DateField()
    max_marks = models.IntegerField(default=100)

    def __str__(self):
        return f"{self.get_exam_type_display()} - {self.academic_year}"


class Mark(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='marks')
    subject = models.CharField(max_length=50)
    marks_obtained = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_absent = models.BooleanField(default=False)

    class Meta:
        unique_together = ['student', 'exam', 'subject']

    def __str__(self):
        return f"{self.student.name} - {self.exam} - {self.subject}: {self.marks_obtained}"
