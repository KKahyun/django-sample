from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, User
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods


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
        },
    )
