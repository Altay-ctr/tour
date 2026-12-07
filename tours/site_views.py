from datetime import date, time

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Booking, Category, Customer, Tour


def home(request):
    tours = Tour.objects.filter(is_active=True).prefetch_related("categories").select_related("details")
    categories = Category.objects.filter(tours__is_active=True).distinct()
    return render(request, "tours/home.html", {
        "tours": tours,
        "categories": categories,
        "today": timezone.localdate().isoformat(),
        "booking_error": request.GET.get("booking_error", ""),
    })


@require_POST
def submit_booking(request):
    full_name = request.POST.get("full_name", "").strip()
    email = request.POST.get("email", "").strip().lower()
    phone = request.POST.get("phone", "").strip()
    tour_id = request.POST.get("tour", "")
    date_value = request.POST.get("date", "")
    time_value = request.POST.get("time", "")
    if not all((full_name, email, phone, tour_id, date_value, time_value)):
        messages.error(request, "Заполните все поля, чтобы отправить заявку.")
        return redirect("home")
    try:
        tour = Tour.objects.get(pk=tour_id, is_active=True)
        booking_date = date.fromisoformat(date_value)
        booking_time = time.fromisoformat(time_value)
        if booking_date < timezone.localdate() or (booking_date == timezone.localdate() and booking_time <= timezone.localtime().time()):
            raise ValueError
    except (Tour.DoesNotExist, ValueError):
        messages.error(request, "Проверьте выбранный тур и дату.")
        return redirect("home")

    User = get_user_model()
    try:
        with transaction.atomic():
            user, created = User.objects.get_or_create(
                username=email,
                defaults={"email": email, "first_name": full_name[:150]},
            )
            if not created and not user.email:
                user.email = email
                user.save(update_fields=["email"])
            customer, _ = Customer.objects.get_or_create(user=user, defaults={"phone": phone})
            if customer.phone != phone:
                customer.phone = phone
                customer.save(update_fields=["phone"])
            Booking.objects.create(customer=customer, tour=tour, date=booking_date, time=booking_time)
    except IntegrityError:
        messages.error(request, "На это время у вас уже есть бронирование. Выберите другое время.")
        return redirect("home")
    messages.success(request, "Заявка отправлена! Мы свяжемся с вами для подтверждения поездки.")
    return redirect("home")
