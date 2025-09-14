
# Create your models here.
from django.db import models
from django.urls import reverse

class SchemeOfWork(models.Model):
    subject = models.CharField(max_length=100)
    grade = models.CharField(max_length=20)
    term = models.CharField(max_length=20)
    week = models.IntegerField()
    topic = models.CharField(max_length=200)
    subtopic = models.CharField(max_length=200, blank=True, null=True)
    objectives = models.TextField()
    activities = models.TextField()
    resources = models.TextField()
    evaluation = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['grade', 'subject', 'week']

    def __str__(self):
        return f"{self.subject} - {self.grade} (Week {self.week})"

    def get_absolute_url(self):
        return reverse('scheme_detail', args=[self.pk])
