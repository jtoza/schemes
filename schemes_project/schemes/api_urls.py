from rest_framework import serializers, viewsets, routers, filters, pagination
from django.db.models import Q
from .models import SchemeOfWork


class SchemeOfWorkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemeOfWork
        fields = [
            'id', 'subject', 'grade', 'term', 'week', 'topic', 'subtopic',
            'objectives', 'activities', 'resources', 'evaluation', 'created_at'
        ]


class DefaultPagination(pagination.PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class SchemeOfWorkViewSet(viewsets.ModelViewSet):
    serializer_class = SchemeOfWorkSerializer
    pagination_class = DefaultPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['subject', 'topic', 'subtopic']
    ordering_fields = ['week', 'subject', 'grade', 'created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = SchemeOfWork.objects.all()
        # Optional filters
        q = self.request.query_params.get('q')
        grade = self.request.query_params.get('grade')
        term = self.request.query_params.get('term')
        week = self.request.query_params.get('week')
        if q:
            qs = qs.filter(Q(subject__icontains=q) | Q(topic__icontains=q) | Q(subtopic__icontains=q))
        if grade:
            qs = qs.filter(grade__iexact=grade)
        if term:
            qs = qs.filter(term__iexact=term)
        if week and week.isdigit():
            qs = qs.filter(week=int(week))
        return qs


router = routers.DefaultRouter()
router.register(r'schemes', SchemeOfWorkViewSet, basename='schemeofwork')

urlpatterns = router.urls
