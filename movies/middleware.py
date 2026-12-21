from django.conf import settings
from django.shortcuts import redirect
from django.urls import reverse


class LoginRequiredMiddleware:
    """
    Закрывает доступ ко всему сайту для неавторизованных пользователей.

    Любой запрос от анонимного пользователя перенаправляется на страницу
    регистрации, кроме "публичных" адресов: страницы входа и регистрации,
    админки, статики и медиафайлов.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.user.is_authenticated:
            allowed_prefixes = [
                reverse("login"),
                reverse("register"),
		"/health",
                "/admin/",
                "/" + settings.STATIC_URL.lstrip("/"),
                "/" + settings.MEDIA_URL.lstrip("/"),
            ]
            if not request.path_info.startswith(tuple(allowed_prefixes)):
                return redirect(reverse("register"))

        return self.get_response(request)
