from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name="home"),
    path('login/', views.login_view, name="login"),
    path('teacher_signup/', views.teacher_signup, name="teacher_signup"),
    path('student_signup/', views.student_signup, name="student_signup"),
    path('admin_dashboard/', views.admin_dashboard, name="admin_dashboard"),
    path('teacher_dashboard/', views.teacher_dashboard, name="teacher_dashboard"),
    path('student_dashboard/', views.student_dashboard, name="student_dashboard"),
    path('approval_list/', views.approval_list, name="approval_list"),  # changed
    path('approve/<int:id>/', views.approve_user, name="approve"),
    path('reject/<int:id>/', views.reject_user, name="reject"),
    path('change-password/', views.change_password, name="change_password"),
    path('student-change-password/', views.student_change_password, name="student_change_password"),
    path('logout/', views.logout_view, name="logout"),
]

