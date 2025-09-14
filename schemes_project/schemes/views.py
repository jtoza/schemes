from django.db.models import Q, Count
from django.urls import reverse_lazy
from django.contrib import messages
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, FormView, TemplateView
from django.contrib.sitemaps import Sitemap
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View
import json
from django.http import HttpResponse
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import login as auth_login

from .models import SchemeOfWork
from .forms import SchemeOfWorkForm, ImportCSVForm


class SchemeListView(ListView):
    model = SchemeOfWork
    template_name = "schemes/home.html"
    context_object_name = "schemes"
    paginate_by = 9

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('landing')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get('q')
        grade = self.request.GET.get('grade')
        term = self.request.GET.get('term')
        if q:
            qs = qs.filter(
                Q(subject__icontains=q) |
                Q(topic__icontains=q) |
                Q(subtopic__icontains=q)
            )
        if grade:
            qs = qs.filter(grade__iexact=grade)
        if term:
            qs = qs.filter(term__iexact=term)
        sort = self.request.GET.get('sort')
        allowed = {
            'week': 'week',
            '-week': '-week',
            'subject': 'subject',
            '-subject': '-subject',
            'grade': 'grade',
            '-grade': '-grade',
            'created': '-created_at',
            '-created': 'created_at',
        }
        if sort in allowed:
            qs = qs.order_by(allowed[sort])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        ctx['selected_grade'] = self.request.GET.get('grade', '')
        ctx['selected_term'] = self.request.GET.get('term', '')
        ctx['sort'] = self.request.GET.get('sort', '')
        ctx['grades'] = SchemeOfWork.objects.values_list('grade', flat=True).distinct().order_by('grade')
        ctx['terms'] = SchemeOfWork.objects.values_list('term', flat=True).distinct().order_by('term')
        return ctx


class AuthLandingView(View):
    template_name = 'registration/landing.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        return render(request, self.template_name, {
            'login_form': AuthenticationForm(request),
            'signup_form': UserCreationForm(),
        })

    def post(self, request):
        action = request.POST.get('action')
        if action == 'login':
            form = AuthenticationForm(request, data=request.POST)
            if form.is_valid():
                user = form.get_user()
                auth_login(request, user)
                messages.success(request, 'Welcome back!')
                return redirect('home')
            login_form = form
            signup_form = UserCreationForm()
        elif action == 'signup':
            form = UserCreationForm(request.POST)
            if form.is_valid():
                user = form.save()
                auth_login(request, user)
                messages.success(request, 'Account created. Welcome!')
                return redirect('home')
            signup_form = form
            login_form = AuthenticationForm(request)
        else:
            login_form = AuthenticationForm(request)
            signup_form = UserCreationForm()
        return render(request, self.template_name, {
            'login_form': login_form,
            'signup_form': signup_form,
        })


class AnalyticsView(TemplateView):
    template_name = "schemes/analytics.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        grade_counts = list(SchemeOfWork.objects.values('grade').annotate(total=Count('id')).order_by('grade'))
        term_counts = list(SchemeOfWork.objects.values('term').annotate(total=Count('id')).order_by('term'))
        subject_counts = list(SchemeOfWork.objects.values('subject').annotate(total=Count('id')).order_by('-total')[:10])

        ctx['grade_labels_json'] = json.dumps([x['grade'] for x in grade_counts])
        ctx['grade_data_json'] = json.dumps([x['total'] for x in grade_counts])
        ctx['term_labels_json'] = json.dumps([x['term'] for x in term_counts])
        ctx['term_data_json'] = json.dumps([x['total'] for x in term_counts])
        ctx['subject_labels_json'] = json.dumps([x['subject'] for x in subject_counts])
        ctx['subject_data_json'] = json.dumps([x['total'] for x in subject_counts])
        ctx['total_count'] = SchemeOfWork.objects.count()
        ctx['unique_grades'] = len({x['grade'] for x in grade_counts})
        ctx['unique_terms'] = len({x['term'] for x in term_counts})
        ctx['unique_subjects'] = len({x['subject'] for x in subject_counts})
        return ctx


class SchemeDetailView(DetailView):
    model = SchemeOfWork
    template_name = "schemes/scheme_detail.html"
    context_object_name = "scheme"


class SchemeCreateView(CreateView):
    model = SchemeOfWork
    form_class = SchemeOfWorkForm
    template_name = "schemes/scheme_form.html"
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        messages.success(self.request, "Scheme created successfully.")
        return super().form_valid(form)


class SchemeUpdateView(UpdateView):
    model = SchemeOfWork
    form_class = SchemeOfWorkForm
    template_name = "schemes/scheme_form.html"
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        messages.success(self.request, "Scheme updated successfully.")
        return super().form_valid(form)


class SchemeDeleteView(DeleteView):
    model = SchemeOfWork
    template_name = "schemes/scheme_confirm_delete.html"
    success_url = reverse_lazy('home')

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Scheme deleted successfully.")
        return super().delete(request, *args, **kwargs)


class SchemeDuplicateView(View):
    def post(self, request, pk):
        obj = get_object_or_404(SchemeOfWork, pk=pk)
        copy = SchemeOfWork.objects.create(
            subject=obj.subject,
            grade=obj.grade,
            term=obj.term,
            week=obj.week,
            topic=(obj.topic + " (Copy)")[:200],
            subtopic=obj.subtopic,
            objectives=obj.objectives,
            activities=obj.activities,
            resources=obj.resources,
            evaluation=obj.evaluation,
        )
        messages.success(request, "Scheme duplicated. You can now edit the copy.")
        from django.urls import reverse
        return redirect(reverse('scheme_edit', args=[copy.pk]))


class SchemeImportView(FormView):
    template_name = "schemes/scheme_import.html"
    form_class = ImportCSVForm
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        import csv, io
        uploaded = form.cleaned_data['file']
        data = uploaded.read().decode('utf-8')
        reader = csv.DictReader(io.StringIO(data))
        created = 0
        for row in reader:
            if not row.get('subject') or not row.get('grade') or not row.get('term') or not row.get('week'):
                continue
            try:
                week = int(row.get('week'))
            except ValueError:
                continue
            SchemeOfWork.objects.create(
                subject=row.get('subject', '').strip(),
                grade=row.get('grade', '').strip(),
                term=row.get('term', '').strip(),
                week=week,
                topic=row.get('topic', '').strip(),
                subtopic=row.get('subtopic', '').strip() or None,
                objectives=row.get('objectives', '').strip(),
                activities=row.get('activities', '').strip(),
                resources=row.get('resources', '').strip(),
                evaluation=row.get('evaluation', '').strip(),
            )
            created += 1
        messages.success(self.request, f"Imported {created} schemes.")
        return super().form_valid(form)


class SchemeSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.5

    def items(self):
        return SchemeOfWork.objects.all()

    def lastmod(self, obj):
        return obj.created_at


def export_schemes_csv(request):
    qs = SchemeOfWork.objects.all()
    q = request.GET.get('q')
    grade = request.GET.get('grade')
    term = request.GET.get('term')
    sort = request.GET.get('sort')
    if q:
        qs = qs.filter(Q(subject__icontains=q) | Q(topic__icontains=q) | Q(subtopic__icontains=q))
    if grade:
        qs = qs.filter(grade__iexact=grade)
    if term:
        qs = qs.filter(term__iexact=term)
    allowed = {
        'week': 'week',
        '-week': '-week',
        'subject': 'subject',
        '-subject': '-subject',
        'grade': 'grade',
        '-grade': '-grade',
        'created': '-created_at',
        '-created': 'created_at',
    }
    if sort in allowed:
        qs = qs.order_by(allowed[sort])

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename=schemes.csv'
    import csv
    writer = csv.writer(response)
    writer.writerow(['subject','grade','term','week','topic','subtopic','objectives','activities','resources','evaluation','created_at'])
    for s in qs:
        writer.writerow([s.subject, s.grade, s.term, s.week, s.topic, s.subtopic or '', s.objectives, s.activities, s.resources, s.evaluation, s.created_at.isoformat()])
    return response
