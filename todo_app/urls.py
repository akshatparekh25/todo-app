from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('add/', views.add_task, name='add_task'),
    path('edit/<int:task_id>/', views.edit_task, name='edit_task'),
    path('delete/<int:task_id>/', views.delete_task, name='delete_task'),

    path('tasks/all/', views.all_tasks, name='all_tasks'),
    path('tasks/today/', views.today_tasks, name='today_tasks'),
    path('tasks/week/', views.this_week_tasks, name='this_week_tasks'),
    path('tasks/completed/', views.completed_tasks, name='completed_tasks'),
    path('tasks/overdue/', views.overdue_tasks, name='overdue_tasks'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]
