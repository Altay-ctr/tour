from django.conf import settings
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    def __str__(self): return self.name

class Tour(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration_minutes = models.PositiveIntegerField()
    categories = models.ManyToManyField(Category, related_name="tours")
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.title

class TourDetails(models.Model):
    tour = models.OneToOneField(Tour, on_delete=models.CASCADE, related_name="details")
    meeting_point = models.CharField(max_length=200)
    maximum_group_size = models.PositiveSmallIntegerField(default=8)
    equipment_included = models.BooleanField(default=True)

class Customer(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customer_profile")
    phone = models.CharField(max_length=30, blank=True)
    def __str__(self): return self.user.get_full_name() or self.user.username

class Booking(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="bookings")
    tour = models.ForeignKey(Tour, on_delete=models.PROTECT, related_name="bookings")
    date = models.DateField()
    time = models.TimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=("customer", "date", "time"), name="one_booking_per_customer_slot")]
        ordering = ("date", "time")

class Comment(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="comments")
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name="comments")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering = ("-created_at",)
