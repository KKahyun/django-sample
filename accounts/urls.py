from django.urls import path
from . import views

urlpatterns = [
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("me/", views.me_view, name="me"),
    path("manager/", views.manager_only_view, name="manager_only"), # 고민 중
    path("role/manager/", views.manager_only_view, name="role_manager"),
    path("role/trainer/", views.trainer_only_view, name="role_trainer"),
    path("role/resident/", views.resident_only_view, name="role_resident"),
    path("role/guest/", views.guest_only_view, name="role_guest"),
]
