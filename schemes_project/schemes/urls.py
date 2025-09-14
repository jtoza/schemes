from django.urls import path
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from .views import (
    SchemeListView, SchemeDetailView,
    SchemeCreateView, SchemeUpdateView, SchemeDeleteView,
    SchemeImportView, SchemeDuplicateView, export_schemes_csv, AnalyticsView,
    AuthLandingView,
)

urlpatterns = [
    path('', AuthLandingView.as_view(), name='landing'),
    path('dashboard/', SchemeListView.as_view(), name='home'),
    path('schemes/<int:pk>/', SchemeDetailView.as_view(), name='scheme_detail'),

    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Password reset flow
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset_form.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),

    # CRUD (protected)
    path('schemes/add/', login_required(SchemeCreateView.as_view()), name='scheme_add'),
    path('schemes/<int:pk>/edit/', login_required(SchemeUpdateView.as_view()), name='scheme_edit'),
    path('schemes/<int:pk>/delete/', login_required(SchemeDeleteView.as_view()), name='scheme_delete'),
    path('schemes/<int:pk>/duplicate/', login_required(SchemeDuplicateView.as_view()), name='scheme_duplicate'),

    # Import/Export
    path('schemes/import/', login_required(SchemeImportView.as_view()), name='scheme_import'),
    path('schemes/export.csv', export_schemes_csv, name='scheme_export_csv'),

    # Analytics
    path('analytics/', AnalyticsView.as_view(), name='analytics'),
]
