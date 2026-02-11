from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CustomUserViewSet, RegisterView

router = DefaultRouter()
router.register("users", CustomUserViewSet, basename="user")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="api-register"),
    path("", include(router.urls)),
]

