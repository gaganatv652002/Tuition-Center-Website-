from django.shortcuts import render, redirect, get_object_or_404
from .models import User
from django.core.mail import send_mail
from django.conf import settings
import random
import string
from .forms import ChangePasswordForm
from django.contrib import messages

def generate_password(length=8):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def generate_username(name):
    base = (name or "user").lower().replace(" ", "")
    username = base + str(random.randint(100, 999))
    while User.objects.filter(username=username).exists():
        username = base + str(random.randint(100, 999))
    return username

def home(request):
    return render(request, "home.html")


def teacher_signup(request):
    if request.method == "POST":
        first_name    = request.POST.get("first_name", "").strip()
        last_name     = request.POST.get("last_name", "").strip()
        
        email         = request.POST.get("email", "").strip()
        phone         = request.POST.get("phone", "").strip()
        qualification = request.POST.get("qualification", "").strip()
        subject       = request.POST.get("subject", "").strip()
        experience    = request.POST.get("experience", "").strip()
        joining_date  = request.POST.get("joining_date", "").strip()

        if not first_name or not email:
            return render(request, "teacher_signup.html",
                          {"error": "First name, username and email are required."})


        if User.objects.filter(email=email).exists():
            return render(request, "teacher_signup.html",
                          {"error": "An account with this email already exists."})

        if User.objects.filter(phone=phone).exists():
            return render(request, "teacher_signup.html",
                          {"error": "An account with this phone number already exists."})

        user = User(
            first_name=first_name,
            last_name=last_name,
            
            email=email,
            phone=phone,
            qualification=qualification,
            subject=subject,
            experience=experience,
            role="TEACHER",
            status="PENDING"
        )
        user.save()

        messages.success(request, "Teacher request sent to admin. Please wait for approval.")
        return redirect("login")  # ← redirect instead of render

    return render(request, "teacher_signup.html")



def student_signup(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name  = request.POST.get("last_name", "").strip()
        email      = request.POST.get("email", "").strip()
        phone      = request.POST.get("phone", "").strip()
        dob        = request.POST.get("dob", "").strip()
        gender     = request.POST.get("gender", "").strip()
        course     = request.POST.get("course", "").strip()

        if not first_name or not email:
            return render(request, "student_signup.html",
                          {"error": "First name, username and email are required."})


        if User.objects.filter(email=email).exists():
            return render(request, "student_signup.html",
                          {"error": "An account with this email already exists."})

        if User.objects.filter(phone=phone).exists():
            return render(request, "student_signup.html",
                          {"error": "An account with this phone number already exists."})

        user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            dob=dob,
            gender=gender,
            course=course,
            role="STUDENT",
            status="PENDING"
        )
        user.save()

        messages.success(request, "Student request sent to admin. Please wait for approval.")
        return redirect("login")  # ← redirect instead of render

    return render(request, "student_signup.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        if not username or not password:
            return render(request, "login.html",
                          {"error": "Username and Password are required"})

        try:
            user = User.objects.get(username=username, password=password)
            if user.role != "ADMIN" and user.status != "APPROVED":
                return render(request, "login.html",
                              {"error": "Your account is not approved by admin."})

            request.session['user_id'] = user.id
            request.session['role'] = user.role
            request.session['username'] = user.username

            if user.role == "ADMIN":
                return redirect("admin_dashboard")
            elif user.role == "TEACHER":
                return redirect("teacher_dashboard")
            elif user.role == "STUDENT":
                return redirect("student_dashboard")

        except User.DoesNotExist:
            return render(request, "login.html",
                          {"error": "Invalid username or password"})

    return render(request, "login.html")


def admin_dashboard(request):
    if request.session.get('role') != "ADMIN":
        return redirect("login")

    pending_count = User.objects.filter(
        status="PENDING"
    ).exclude(role="ADMIN").count()

    pending_users = User.objects.filter(status="PENDING").exclude(role="ADMIN")

    return render(request, "admin_dashboard.html", {
        "pending_count": pending_count,
        "users": pending_users
    })

def approve_user(request, id):
    if request.session.get('role') != "ADMIN":
        return redirect("login")

    user = get_object_or_404(User, id=id)

    username = generate_username(user.first_name)
    password = generate_password()

    user.username = username
    user.password = password
    user.status = "APPROVED"
    user.save()
    send_mail(
        "Account Approved - Alpha Tuition Centre",
        f"""
Hello {user.first_name},

Your account has been approved.

Login Credentials:
Username: {username}
Password: {password}

Thank you,
Alpha Tuition Centre
        """,
        settings.EMAIL_HOST_USER,
        [user.email],
        fail_silently=False,
    )

    return redirect("admin_dashboard")

def reject_user(request, id):
    if request.session.get('role') != "ADMIN":
        return redirect("login")

    user = get_object_or_404(User, id=id)
    user.status = "REJECTED"
    user.save()

    return redirect("admin_dashboard")

def teacher_dashboard(request):
    if request.session.get('role') != "TEACHER":
        return redirect("login")

    return render(request, "teacher_dashboard.html")


def student_dashboard(request):
    if request.session.get('role') != "STUDENT":
        return redirect("login")

    return render(request, "student_dashboard.html")

def logout_view(request):
    request.session.flush()
    return redirect("home")

def approval_list(request):
    if request.session.get('role') != "ADMIN":
        return redirect("login")
    users = User.objects.exclude(role="ADMIN")
    return render(request, "approval_list.html", {"users": users})

def change_password(request):
    if not request.session.get('user_id'):
        return redirect("login")

    user_id = request.session.get('user_id')
    user = User.objects.get(id=user_id)

    if request.method == "POST":
        current_password  = request.POST.get('current_password', '').strip()
        new_password      = request.POST.get('new_password', '')
        confirm_password  = request.POST.get('confirm_password', '')
        if user.password != current_password:
            messages.error(request, "Current password is incorrect.")
            return render(request, "change_password.html")
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return render(request, "change_password.html")
        user.password = new_password
        user.save()
        messages.success(request, "Password changed successfully. Please log in again.")
        request.session.flush()
        return redirect("login")
    return render(request, "change_password.html")


def student_change_password(request):
    if not request.session.get('user_id'):
        return redirect("login")

    user_id = request.session.get('user_id')
    user = User.objects.get(id=user_id)

    if request.method == "POST":
        current_password  = request.POST.get('current_password', '').strip()
        new_password      = request.POST.get('new_password', '')
        confirm_password  = request.POST.get('confirm_password', '')
        if user.password != current_password:
            messages.error(request, "Current password is incorrect.")
            return render(request, "change_password.html")
        if new_password != confirm_password:
            messages.error(request, "New passwords do not match.")
            return render(request, "change_password.html")
        user.password = new_password
        user.save()
        messages.success(request, "Password changed successfully. Please log in again.")
        request.session.flush()
        return redirect("login")
    return render(request, "student_change_password.html")