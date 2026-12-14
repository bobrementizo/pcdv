from django.core.exceptions import ValidationError
from django.db import models


class Person(models.Model):
    """
    A church member or attendee.

    The discipleship tree is an adjacency list: each Person optionally points
    to the Person who discipled them. Walking `person.disciples.all()` gives
    direct disciples; walking `person.discipled_by` chains up to the root.
    """

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        INACTIVE = "inactive", "Inactive"
        VISITOR = "visitor", "Visitor"

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True, null=True)
    phone = models.CharField(max_length=30, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    date_joined = models.DateField(
        blank=True,
        null=True,
        help_text="Date the person joined the church or started attending.",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    # Adjacency list — the person who directly disciples this person.
    # SET_NULL means deleting a discipler does not cascade-delete their disciples.
    discipled_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="disciples",
        verbose_name="Discipled by",
        help_text="Leave blank if this person is the root of their network.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Person"
        verbose_name_plural = "People"
        ordering = ["last_name", "first_name"]
        indexes = [
            models.Index(fields=["last_name", "first_name"]),
            models.Index(fields=["discipled_by"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def disciple_count(self):
        """Direct disciples only."""
        return self.disciples.count()

    def clean(self):
        super().clean()
        if self.discipled_by_id is None:
            return
        if self.pk is not None and self.discipled_by_id == self.pk:
            raise ValidationError({"discipled_by": "A person cannot disciple themselves."})
        if self.pk is not None and any(
            a.pk == self.pk for a in self.discipled_by.get_ancestors()
        ):
            raise ValidationError(
                {"discipled_by": "This would create a loop in the discipleship tree."}
            )

    def get_ancestors(self):
        """
        Walk up the tree and return a list of Person objects from
        direct discipler up to the network root.
        Stops after 100 hops to guard against accidental cycles.
        """
        ancestors = []
        current = self.discipled_by
        hops = 0
        while current is not None and hops < 100:
            ancestors.append(current)
            current = current.discipled_by
            hops += 1
        return ancestors
