from django.contrib import admin
from django.utils.html import format_html
from .models import Person


class DiscipleInline(admin.TabularInline):
    model = Person
    fk_name = "discipled_by"
    fields = ("first_name", "last_name", "email", "status")
    extra = 0
    show_change_link = True
    verbose_name = "Direct Disciple"
    verbose_name_plural = "Direct Disciples"


@admin.register(Person)
class PersonAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "phone",
        "status",
        "discipled_by",
        "disciple_count_display",
        "date_joined",
    )
    list_filter = ("status", "date_joined")
    search_fields = ("first_name", "last_name", "email", "phone")
    ordering = ("last_name", "first_name")
    autocomplete_fields = ("discipled_by",)
    readonly_fields = ("created_at", "updated_at")
    inlines = [DiscipleInline]

    fieldsets = (
        (
            "Personal Information",
            {
                "fields": (
                    ("first_name", "last_name"),
                    "email",
                    "phone",
                    "date_of_birth",
                    "date_joined",
                    "status",
                )
            },
        ),
        (
            "Discipleship",
            {
                "fields": ("discipled_by",),
                "description": (
                    "Select the person who directly disciples this person. "
                    "Leave blank if this person is the root of their network."
                ),
            },
        ),
        (
            "Record Info",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    @admin.display(description="Direct Disciples")
    def disciple_count_display(self, obj):
        count = obj.disciple_count
        if count == 0:
            return "0"
        url = f"/admin/members/person/?discipled_by__id__exact={obj.pk}"
        return format_html('<a href="{}">{}</a>', url, count)
