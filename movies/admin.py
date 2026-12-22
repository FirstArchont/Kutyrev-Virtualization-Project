from django.contrib import admin, messages
from .models import User, City, Movie, Show, Ticket
from .serverless_sync import sync_show


admin.site.register(User)
admin.site.register(City)
admin.site.register(Movie)


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

        try:
            result = sync_show(obj)
            self.message_user(
                request,
                f"Сеанс #{obj.pk} синхронизирован с YDB: {result.get('status')}",
                messages.SUCCESS,
            )
        except Exception as exc:
            self.message_user(
                request,
                f"Сеанс сохранён в PostgreSQL, но синхронизация с YDB не удалась: {exc}",
                messages.WARNING,
            )


admin.site.register(Ticket)
