from rest_framework import serializers
from django.db.models import Q
from django.utils import timezone
from .models import Booking, Category, Comment, Customer, Tour, TourDetails

class CategorySerializer(serializers.ModelSerializer):
    class Meta: model = Category; fields = ("id", "name", "slug")

class TourDetailsSerializer(serializers.ModelSerializer):
    class Meta: model = TourDetails; fields = ("meeting_point", "maximum_group_size", "equipment_included")

class TourSerializer(serializers.ModelSerializer):
    categories = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), many=True)
    details = TourDetailsSerializer(required=False)
    class Meta:
        model = Tour
        fields = ("id", "title", "description", "price", "duration_minutes", "categories", "is_active", "details")
    def create(self, validated_data):
        details = validated_data.pop("details", None)
        categories = validated_data.pop("categories")
        tour = Tour.objects.create(**validated_data)
        tour.categories.set(categories)
        if details: TourDetails.objects.create(tour=tour, **details)
        return tour
    def update(self, instance, validated_data):
        details = validated_data.pop("details", None)
        instance = super().update(instance, validated_data)
        if details is not None: TourDetails.objects.update_or_create(tour=instance, defaults=details)
        return instance

class CustomerSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source="user.id", read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    class Meta: model = Customer; fields = ("id", "user_id", "username", "phone")

class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ("id", "customer", "tour", "date", "time", "created_at")
        read_only_fields = ("created_at",)

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "customer", "tour", "text", "created_at")
        read_only_fields = ("created_at",)
    def validate(self, attrs):
        customer = attrs.get("customer", getattr(self.instance, "customer", None))
        tour = attrs.get("tour", getattr(self.instance, "tour", None))
        if customer and tour:
            now = timezone.localtime()
            attended = Booking.objects.filter(customer=customer, tour=tour).filter(
                Q(date__lt=now.date()) | Q(date=now.date(), time__lt=now.time())
            ).exists()
            if not attended:
                raise serializers.ValidationError("Комментарий можно оставить после завершения забронированного тура.")
        return attrs
