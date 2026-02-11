from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError
from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import serializers, status, viewsets, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

User = get_user_model()


class RegisterSerializer(serializers.Serializer):
    last_name = serializers.CharField(max_length=150)
    first_name = serializers.CharField(max_length=150)
    phone = serializers.CharField(max_length=20)
    password = serializers.CharField(write_only=True, min_length=6)

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value


class RegisterView(APIView):
    """
    API endpoint for registering a new user.
    Used by the Flutter mobile app.
    """

    authentication_classes: list = []
    permission_classes: list = []

    @swagger_auto_schema(
        request_body=RegisterSerializer,
        responses={
            201: openapi.Response(
                description="User registered successfully.",
                examples={
                    "application/json": {
                        "detail": "User registered successfully.",
                        "user": {
                            "id": 1,
                            "first_name": "Атай",
                            "last_name": "Уул",
                            "phone": "+996555123456",
                        },
                    }
                },
            ),
            400: openapi.Response(
                description="Validation error.",
                examples={
                    "application/json": {
                        "detail": "Validation error.",
                        "errors": {"phone": ["Этот телефон уже используется."]},
                    }
                },
            ),
        },
    )
    def post(self, request) -> Response:
        serializer = RegisterSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"detail": "Validation error.", "errors": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data

        try:
            user = User.objects.create_user(
                username=data["phone"],
                first_name=data["first_name"],
                last_name=data["last_name"],
                phone=data["phone"],
                password=data["password"],
            )
        except IntegrityError:
            return Response(
                {
                    "detail": "User with this phone already exists.",
                    "errors": {
                        "phone": [
                            "Пользователь с таким телефоном уже существует."
                        ]
                    },
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail": "User registered successfully.",
                "user": {
                    "id": user.id,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "phone": user.phone,
                },
            },
            status=status.HTTP_201_CREATED,
        )


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "first_name", "last_name", "phone", "is_active", "is_staff"]
        read_only_fields = ["id"]


class CustomUserViewSet(viewsets.ModelViewSet):
    """
    Full CRUD for users (admin only via API).
    """

    queryset = User.objects.all().order_by("-id")
    serializer_class = CustomUserSerializer
    permission_classes = [permissions.IsAdminUser]

