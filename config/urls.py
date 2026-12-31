from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='today.html'), name='today'),
    path('login/', TemplateView.as_view(template_name='login.html'), name='login-page'),
    path('register/', TemplateView.as_view(template_name='register.html'), name='register-page'),
    path('habits/', TemplateView.as_view(template_name='habits.html'), name='habits-page'),
    path('leaderboard/', TemplateView.as_view(template_name='leaderboard.html'), name='leaderboard-page'),
    path('profile/', TemplateView.as_view(template_name='profile.html'), name='profile-page'),
    path('settings/', TemplateView.as_view(template_name='settings.html'), name='settings-page'),
    path('api/', include('accounts.urls')),
    path('api/', include('habits.urls')),
]
