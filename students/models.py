from django.db import models
from accounts.models import Section, AcademicYear


class Student(models.Model):
    admission_number = models.CharField(max_length=20, unique=True)
    hall_ticket_number = models.CharField(max_length=20, blank=True)
    name = models.CharField(max_length=100)
    father_name = models.CharField(max_length=100)
    mother_name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=15)
    aadhaar = models.CharField(max_length=12, blank=True)
    address = models.TextField(blank=True)
    photo = models.ImageField(upload_to='students/photos/', blank=True, null=True)
    section = models.ForeignKey(Section, on_delete=models.SET_NULL, null=True, related_name='students')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.SET_NULL, null=True)
    date_of_admission = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.admission_number} - {self.name}"

    @property
    def year(self):
        return self.section.year if self.section else None

    @property
    def group(self):
        return self.section.group if self.section else None
