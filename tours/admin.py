from django.contrib import admin
from .models import Booking, Category, Comment, Customer, Tour, TourDetails
admin.site.register((Category, Tour, TourDetails, Customer, Booking, Comment))
