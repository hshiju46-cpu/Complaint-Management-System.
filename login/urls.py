from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage_officers/', views.manage_officers, name='manage_officers'),
    path('manage_categories/', views.manage_categories, name='manage_categories'),
    path('assign_complaints/', views.assign_complaints, name='assign_complaints'),

    path('officer_dashboard/', views.officer_dashboard, name='officer_dashboard'),
    path('officer_charts/', views.officer_charts, name='officer_charts'),
    path('update_complaint/<int:id>/', views.update_complaint, name='update_complaint'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('submit_complaint/', views.submit_complaint, name='submit_complaint'),
    path('view_complaint_status/<int:id>/', views.view_complaint_status, name='view_complaint_status'),
    path('add_feedback/<int:id>/', views.add_feedback, name='add_feedback'),
    
    path('profile/', views.profile_view, name='profile'),
    path('edit_profile/', views.edit_profile_view, name='edit_profile'),

]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

