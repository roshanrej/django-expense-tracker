from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Q
from django.db import IntegrityError
from database.models import CategoryTemplate, Category, Transaction
from decimal import Decimal

User = get_user_model()



# Landing Page


def landing_page(request):
    return render(request, "landing_page.html")



# Register


def user_register(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            return render(request, "landing_page.html", {"error": "Username and password are required."})

        if User.objects.filter(username=username).exists():
            return render(request, "landing_page.html", {"error": "Username already exists."})

        user = User.objects.create_user(username=username, password=password)

        login(request, user)
        messages.success(request, "Account created successfully.")
        return redirect("dashboard")

    return render(request, "landing_page.html")



# Login


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            return render(request, "login.html", {"error": "Username and password are required."})

        user = authenticate(request, username=username, password=password)

        if user is None:
            return render(request, "login.html", {"error": "Invalid credentials"})

        login(request, user)
        return redirect("dashboard")

    return render(request, "login.html")



# Logout


@login_required
def user_logout(request):
    logout(request)
    return redirect("landing")



# Dashboard


@login_required
def dashboard(request):
    user = request.user
    categories = Category.objects.filter(user=user).order_by("name")
    transactions = Transaction.objects.filter(user=user).select_related("category").order_by("-created_at")[:10]
  

    totals = Transaction.objects.filter(user=user).aggregate(
        total_debit=Sum("amount", filter=Q(type="DEBIT")),
        total_credit=Sum("amount", filter=Q(type="CREDIT")),
    )
    total_debit = totals["total_debit"] or 0
    total_credit = totals["total_credit"] or 0

    return render(
        request,
        "dashboard.html",
        {
            "user": user,
            "categories": categories,
            "transactions": transactions,
            "total_debit": total_debit,
            "total_credit": total_credit,
            "net_balance": total_credit - total_debit,
        },
    )



# Add Category


@login_required
def add_category(request):
    if request.method == "POST":
        
        
        original=request.POST.get("category-name", "").strip()
        category_name = original.lower()
        user = request.user

        if not category_name:
            messages.error(request, "Category name cannot be empty.")
            return redirect("dashboard")

        template = CategoryTemplate.objects.filter(name=category_name).first()

        try:
            _, created = Category.objects.get_or_create(
                user=user,
                name=category_name,
                defaults={"template": template}
            )
            if created:
                messages.success(request, f"Category '{original}' added.")
            else:
                messages.info(request, f"Category '{original}' already exists.")
        except IntegrityError:
            messages.error(request, "Category already exists.")

        return redirect("dashboard") 

    return redirect("dashboard")



# Add Transaction


@login_required
def transaction(request):
    if request.method == "POST":

        user = request.user
        category_id = request.POST.get("category-id")
        amount = request.POST.get("amount", "").strip()
        tx_type = request.POST.get("type", "").strip()
        note = request.POST.get("note", "").strip()

        if not category_id or not amount or not tx_type:
            messages.error(request, "Category, amount, and type are required.")
            return redirect("dashboard")

        if tx_type not in ("DEBIT", "CREDIT"):
            messages.error(request, "Invalid transaction type.")
            return redirect("dashboard")

        try:
            amount = Decimal(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messages.error(request, "Invalid amount.")
            return redirect("dashboard")

        # Try to get existing category
        try:
            category = Category.objects.get(id=category_id, user=user)
        except Category.DoesNotExist:
            messages.error(request, "Invalid category.")
            return redirect("dashboard")
        
        if not category:
            messages.error(request,"Category isnt valid.")
            return redirect("dashboard")

        totals = Transaction.objects.filter(user=user).aggregate(
        total_debit=Sum("amount", filter=Q(type="DEBIT")),
        total_credit=Sum("amount", filter=Q(type="CREDIT")),
    )
        total_debit = totals["total_debit"] or 0
        total_credit = totals["total_credit"] or 0
        net_balance=total_credit-total_debit

        if tx_type=="DEBIT" and net_balance<amount:
            messages.error(request, "Insufficient balance.")
            return redirect("dashboard")
            

        try:
            Transaction.objects.create(
                user=user,
                category=category,
                amount=amount,
                type=tx_type,
                note=note
            )
            messages.success(request, "Transaction added.")
        except Exception:

            messages.error(request, "Transaction failed.")

        return redirect("dashboard")

    return redirect("dashboard")
