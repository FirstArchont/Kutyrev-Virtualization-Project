from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
from django.views.static import serve


def health(request):
    return JsonResponse({"status": "ok"})


def test_500(request):
    return JsonResponse({"error": "Test HTTP 500"}, status=500)


urlpatterns = [
    path('test-500/', test_500),
    path('health', health),
    path('media/<path:path>', serve, {'document_root': settings.MEDIA_ROOT}),
    path('admin/', admin.site.urls),
    path('', include('movies.urls'))
]

urlpatterns += static(settings.STATIC_URL,
                        document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL,
                          document_root=settings.MEDIA_ROOT)
    
