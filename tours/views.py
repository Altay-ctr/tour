from rest_framework import viewsets
from .models import Booking, Category, Comment, Customer, Tour
from .serializers import BookingSerializer, CategorySerializer, CommentSerializer, CustomerSerializer, TourSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
class TourViewSet(viewsets.ModelViewSet):
    queryset = Tour.objects.prefetch_related("categories").select_related("details")
    serializer_class = TourSerializer
class CustomerViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Customer.objects.select_related("user")
    serializer_class = CustomerSerializer
class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.select_related("customer", "tour")
    serializer_class = BookingSerializer
class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.select_related("customer", "tour")
    serializer_class = CommentSerializer
