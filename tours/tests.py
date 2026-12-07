from datetime import date, time
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .models import Booking, Category, Comment, Customer, Tour
from django.urls import reverse

class TourApiTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.category, _ = Category.objects.get_or_create(name="Конный", slug="horse")
        self.tour = Tour.objects.create(title="Горная тропа", description="Прогулка", price="15000.00", duration_minutes=120)
        self.tour.categories.add(self.category)
        user = get_user_model().objects.create_user(username="anna", password="secret")
        self.customer = Customer.objects.create(user=user, phone="+77000000000")
    def test_category_and_tour_post_and_list(self):
        self.assertEqual(self.api.post("/api/categories/", {"name": "Прогулочный", "slug": "walking-test"}, format="json").status_code, 201)
        response = self.api.post("/api/tours/", {"title": "Лесной маршрут", "description": "Маршрут", "price": "9000.00", "duration_minutes": 60, "categories": [self.category.id], "details": {"meeting_point": "Центр", "maximum_group_size": 5, "equipment_included": True}}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.api.get("/api/tours/").status_code, 200)
    def test_duplicate_customer_slot_is_rejected_even_for_another_tour(self):
        data = {"customer": self.customer.id, "tour": self.tour.id, "date": "2027-06-01", "time": "10:00:00"}
        self.assertEqual(self.api.post("/api/bookings/", data, format="json").status_code, 201)
        other = Tour.objects.create(title="Другой", description="", price="1.00", duration_minutes=30)
        data["tour"] = other.id
        self.assertEqual(self.api.post("/api/bookings/", data, format="json").status_code, 400)
        self.assertEqual(Booking.objects.count(), 1)
    def test_multiple_comments_require_a_booking(self):
        payload = {"customer": self.customer.id, "tour": self.tour.id, "text": "Отличный маршрут"}
        self.assertEqual(self.api.post("/api/comments/", payload, format="json").status_code, 400)
        Booking.objects.create(customer=self.customer, tour=self.tour, date=date(2025, 6, 1), time=time(10, 0))
        self.assertEqual(self.api.post("/api/comments/", payload, format="json").status_code, 201)
        payload["text"] = "Ещё один комментарий"
        self.assertEqual(self.api.post("/api/comments/", payload, format="json").status_code, 201)
        self.assertEqual(Comment.objects.count(), 2)
    def test_customer_list(self):
        response = self.api.get("/api/customers/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["username"], "anna")


class TourWebsiteTests(TestCase):
    def setUp(self):
        self.category, _ = Category.objects.get_or_create(name="Конный", slug="horse")
        self.tour = Tour.objects.create(title="Долина цветов", description="Путь через долину", price="12000.00", duration_minutes=120)
        self.tour.categories.add(self.category)

    def test_homepage_shows_tour_catalog(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ближе к природе")
        self.assertContains(response, "Долина цветов")
        self.assertContains(response, "БИШКЕК")
        self.assertContains(response, "сом / человек")
        self.assertNotContains(response, "₸")

    def test_booking_form_creates_customer_and_booking(self):
        response = self.client.post(reverse("submit_booking"), {
            "full_name": "Алия", "email": "aliya@example.com", "phone": "+77001234567",
            "tour": self.tour.id, "date": "2027-08-01", "time": "10:30",
        })
        self.assertRedirects(response, "/")
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(Customer.objects.count(), 1)

    def test_duplicate_website_booking_is_rejected(self):
        data = {"full_name": "Алия", "email": "aliya@example.com", "phone": "+77001234567",
                "tour": self.tour.id, "date": "2027-08-01", "time": "10:30"}
        self.client.post(reverse("submit_booking"), data)
        response = self.client.post(reverse("submit_booking"), data, follow=True)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertContains(response, "у вас уже есть бронирование")
