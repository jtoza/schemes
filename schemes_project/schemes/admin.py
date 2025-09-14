from django.contrib import admin
from django.http import HttpResponse
import csv
from .models import SchemeOfWork

@admin.register(SchemeOfWork)
class SchemeAdmin(admin.ModelAdmin):
    list_display = ('subject', 'grade', 'term', 'week', 'topic')
    search_fields = ('subject', 'topic', 'subtopic')
    list_filter = ('grade', 'term')
    date_hierarchy = 'created_at'
    ordering = ('grade', 'subject', 'week')
    list_per_page = 25
    actions = ['export_as_csv']

    def export_as_csv(self, request, queryset):
        meta = self.model._meta
        field_names = [f.name for f in meta.fields]

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename=schemes_export.csv'
        writer = csv.writer(response)
        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([getattr(obj, f) for f in field_names])
        return response

    export_as_csv.short_description = "Export selected to CSV"

