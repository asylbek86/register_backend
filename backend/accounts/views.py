import json
from http import HTTPStatus

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt


User = get_user_model()


@csrf_exempt
def register(request: HttpRequest) -> JsonResponse:
    """
    Simple JSON API endpoint to register a new user.

    Expected JSON body:
    {
        "last_name": "...",
        "first_name": "...",
        "phone": "...",
        "password": "..."
    }
    """

    if request.method != "POST":
        return JsonResponse(
            {"detail": "Method not allowed."},
            status=HTTPStatus.METHOD_NOT_ALLOWED,
        )

    try:
        data = json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        return JsonResponse(
            {"detail": "Invalid JSON body."},
            status=HTTPStatus.BAD_REQUEST,
        )

    last_name = (data.get("last_name") or "").strip()
    first_name = (data.get("first_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    errors: dict[str, list[str]] = {}

    if not last_name:
        errors.setdefault("last_name", []).append("Фамилия обязательна.")
    if not first_name:
        errors.setdefault("first_name", []).append("Имя обязательно.")
    if not phone:
        errors.setdefault("phone", []).append("Номер телефона обязателен.")
    if not password:
        errors.setdefault("password", []).append("Пароль обязателен.")

    if password:
        try:
            validate_password(password)
        except Exception as exc:  # noqa: BLE001
            errors.setdefault("password", []).extend(
                [str(e) for e in getattr(exc, "error_list", [exc])]
            )

    if errors:
        return JsonResponse(
            {"detail": "Validation error.", "errors": errors},
            status=HTTPStatus.BAD_REQUEST,
        )

    try:
        user = User.objects.create_user(
            username=phone,  # simplest: username = phone
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            password=password,
        )
    except IntegrityError:
        return JsonResponse(
            {
                "detail": "User with this phone already exists.",
                "errors": {"phone": ["Пользователь с таким телефоном уже существует."]},
            },
            status=HTTPStatus.BAD_REQUEST,
        )

    return JsonResponse(
        {
            "detail": "User registered successfully.",
            "user": {
                "id": user.id,
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone": user.phone,
            },
        },
        status=HTTPStatus.CREATED,
    )

