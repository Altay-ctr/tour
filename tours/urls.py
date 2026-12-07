from rest_framework.routers import DefaultRouter
from .views import BookingViewSet, CategoryViewSet, CommentViewSet, CustomerViewSet, TourViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("tours", TourViewSet)
router.register("customers", CustomerViewSet)
router.register("bookings", BookingViewSet)
router.register("comments", CommentViewSet)
urlpatterns = router.urls
