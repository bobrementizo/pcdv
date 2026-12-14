from django.contrib import admin
from django.utils.html import format_html
from .models import Network, DiscipleshipGroup, GroupMembership


class GroupMembershipInline(admin.TabularInline):
    model = GroupMembership
    fields = ("person", "role", "date_joined", "date_left", "notes")
    autocomplete_fields = ("person",)
    extra = 1
    show_change_link = True


class DiscipleshipGroupInline(admin.TabularInline):
    model = DiscipleshipGroup
    fields = ("name", "leader", "meeting_day", "is_active")
    autocomplete_fields = ("leader",)
    extra = 0
    show_change_link = True


@admin.register(Network)
class NetworkAdmin(admin.ModelAdmin):
    list_display = ("name", "head", "group_count_display", "total_members_display", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "head__first_name", "head__last_name")
    autocomplete_fields = ("head",)
    inlines = [DiscipleshipGroupInline]

    @admin.display(description="Groups")
    def group_count_display(self, obj):
        count = obj.group_count
        url = f"/admin/groups/discipleshipgroup/?network__id__exact={obj.pk}"
        return format_html('<a href="{}">{}</a>', url, count)

    @admin.display(description="Total Members")
    def total_members_display(self, obj):
        return obj.total_members


@admin.register(DiscipleshipGroup)
class DiscipleshipGroupAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "leader",
        "network",
        "member_count_display",
        "meeting_day",
        "meeting_time",
        "is_active",
    )
    list_filter = ("is_active", "meeting_day", "network")
    search_fields = (
        "name",
        "leader__first_name",
        "leader__last_name",
        "network__name",
    )
    autocomplete_fields = ("leader", "network")
    inlines = [GroupMembershipInline]

    fieldsets = (
        (
            "Group Info",
            {"fields": ("name", "network", "leader", "is_active")},
        ),
        (
            "Meeting Details",
            {"fields": ("meeting_day", "meeting_time", "meeting_location")},
        ),
    )

    @admin.display(description="Members")
    def member_count_display(self, obj):
        count = obj.member_count
        url = f"/admin/groups/groupmembership/?group__id__exact={obj.pk}"
        return format_html('<a href="{}">{}</a>', url, count)


@admin.register(GroupMembership)
class GroupMembershipAdmin(admin.ModelAdmin):
    list_display = ("person", "group", "role", "date_joined", "date_left")
    list_filter = ("role", "group__network", "date_left")
    search_fields = (
        "person__first_name",
        "person__last_name",
        "group__name",
    )
    autocomplete_fields = ("person", "group")
    date_hierarchy = "date_joined"

    def get_queryset(self, request):
        return (
            super()
            .get_queryset(request)
            .select_related("person", "group", "group__network", "group__leader")
        )
