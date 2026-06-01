from django.contrib import admin
from .models import User, AcademicYear, Group, Section

admin.site.register(AcademicYear)
admin.site.register(Group)
admin.site.register(Section)
admin.site.register(User)
