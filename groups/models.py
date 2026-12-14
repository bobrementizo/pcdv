from django.db import models
from members.models import Person


class Network(models.Model):
    """
    A downline network — one Person at the top discipling a tree of groups.
    PROTECT on head means you cannot delete a Person who leads a network
    without explicitly reassigning first.
    """
    name = models.CharField(max_length=200, unique=True)
    head = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="networks_headed",
        help_text="The person at the top of this downline network.",
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Network"
        verbose_name_plural = "Networks"
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def group_count(self):
        return self.groups.count()

    @property
    def total_members(self):
        """Distinct people currently active in any group of this network."""
        return (
            GroupMembership.objects.filter(group__network=self, date_left__isnull=True)
            .values("person")
            .distinct()
            .count()
        )


class DiscipleshipGroup(models.Model):
    """
    A small group led by one Person, optionally belonging to a Network.
    Members are tracked through GroupMembership to preserve join/leave history.
    """

    class MeetingDay(models.TextChoices):
        MONDAY = "MON", "Monday"
        TUESDAY = "TUE", "Tuesday"
        WEDNESDAY = "WED", "Wednesday"
        THURSDAY = "THU", "Thursday"
        FRIDAY = "FRI", "Friday"
        SATURDAY = "SAT", "Saturday"
        SUNDAY = "SUN", "Sunday"

    name = models.CharField(max_length=200)
    network = models.ForeignKey(
        Network,
        on_delete=models.PROTECT,
        related_name="groups",
        null=True,
        blank=True,
        help_text="The network this group belongs to. Optional for standalone groups.",
    )
    leader = models.ForeignKey(
        Person,
        on_delete=models.PROTECT,
        related_name="groups_led",
        help_text="The Person who leads this group.",
    )
    meeting_day = models.CharField(
        max_length=3,
        choices=MeetingDay.choices,
        blank=True,
    )
    meeting_time = models.TimeField(blank=True, null=True)
    meeting_location = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    members = models.ManyToManyField(
        Person,
        through="GroupMembership",
        related_name="discipleship_groups",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Discipleship Group"
        verbose_name_plural = "Discipleship Groups"
        ordering = ["name"]
        indexes = [
            models.Index(fields=["network", "leader"]),
        ]

    def __str__(self):
        return f"{self.name} (led by {self.leader})"

    @property
    def member_count(self):
        """Current members only — excludes people who have left."""
        return self.memberships.filter(date_left__isnull=True).count()


class GroupMembership(models.Model):
    """
    Explicit through model for Person <-> DiscipleshipGroup.
    Records role, join date, leave date, and notes per membership.
    A person can rejoin a group after leaving — the partial unique constraint
    prevents duplicate active memberships with the same start date.
    """

    class Role(models.TextChoices):
        MEMBER = "member", "Member"
        ASSISTANT_LEADER = "assistant_leader", "Assistant Leader"

    person = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name="group_memberships",
    )
    group = models.ForeignKey(
        DiscipleshipGroup,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
    )
    date_joined = models.DateField(blank=True, null=True)
    date_left = models.DateField(
        blank=True,
        null=True,
        help_text="Leave blank if the person is still in this group.",
    )
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = "Group Membership"
        verbose_name_plural = "Group Memberships"
        ordering = ["group", "person"]
        constraints = [
            models.UniqueConstraint(
                fields=["person", "group", "date_joined"],
                name="unique_membership_per_group_start",
                condition=models.Q(date_joined__isnull=False),
            )
        ]

    def __str__(self):
        return f"{self.person} in {self.group.name}"
