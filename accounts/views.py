from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods
from django.http import HttpResponseForbidden
from functools import wraps

@require_http_methods(["GET", "POST"])
def signup_view(request):
    if request.method == "GET":
        return render(request, "signup.html")

    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "").strip()

    if not username or not password:
        return render(request, "signup.html", {"error": "아이디와 비밀번호를 입력해주세요."})

    if User.objects.filter(username=username).exists():
        return render(request, "signup.html", {"error": "이미 존재하는 아이디입니다."})

    # 1) 유저 생성
    user = User.objects.create_user(username=username, password=password)

    # 2) 권한(그룹) 부여: Manager 그룹에 자동 배정
    manager_group, _ = Group.objects.get_or_create(name="Manager")
    user.groups.add(manager_group)

    # 3) 가입 후 자동 로그인
    login(request, user)

    return redirect("me")


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.method == "GET":
        return render(request, "login.html")

    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "").strip()

    user = authenticate(request, username=username, password=password)
    if user is None:
        return render(request, "login.html", {"error": "아이디 또는 비밀번호가 올바르지 않습니다."})

    login(request, user)
    return redirect("me")


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def me_view(request):
    group_names = list(request.user.groups.values_list("name", flat=True))
    is_manager = "Manager" in group_names

    return render(
        request,
        "me.html",
        {
            "username": request.user.username,
            "groups": group_names,
            "is_manager": is_manager,
            "is_superuser": request.user.is_superuser,
            "is_staff": request.user.is_staff,
        },
    )

def manager_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        # 1) 로그인 안 했으면 로그인 페이지로
        if not request.user.is_authenticated:
            return redirect("login")

        # 2) superuser는 통과
        if request.user.is_superuser:
            return view_func(request, *args, **kwargs)

        # 3) Manager 그룹인지 확인
        if request.user.groups.filter(name="Manager").exists():
            return view_func(request, *args, **kwargs)

        # 4) 아니면 403
        return HttpResponseForbidden("권한이 없습니다. (Manager 전용)")
    return _wrapped

# @manager_required
# def manager_only_view(request):
#     return render(request, "manager_only.html", {"username": request.user.username})

def group_required(group_name: str):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            # 1) 로그인 확인
            if not request.user.is_authenticated:
                return redirect("login")

            # 2) superuser는 모든 그룹 페이지 통과
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # 3) 그룹 확인
            if request.user.groups.filter(name=group_name).exists():
                return view_func(request, *args, **kwargs)

            return HttpResponseForbidden(f"권한이 없습니다. ({group_name} 전용)")
        return _wrapped
    return decorator

@group_required("Manager")
def manager_only_view(request):
    return render(request, "role_only.html", {"role": "Manager", "username": request.user.username})

@group_required("Trainer")
def trainer_only_view(request):
    return render(request, "role_only.html", {"role": "Trainer", "username": request.user.username})

@group_required("Resident")
def resident_only_view(request):
    return render(request, "role_only.html", {"role": "Resident", "username": request.user.username})

@group_required("Guest")
def guest_only_view(request):
    return render(request, "role_only.html", {"role": "Guest", "username": request.user.username})
