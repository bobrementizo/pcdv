from django.test import TestCase
from .models import Person


class PersonModelTest(TestCase):
    def setUp(self):
        self.root = Person.objects.create(
            first_name="Alice", last_name="Root", email="alice@example.com"
        )
        self.child = Person.objects.create(
            first_name="Bob",
            last_name="Child",
            email="bob@example.com",
            discipled_by=self.root,
        )
        self.grandchild = Person.objects.create(
            first_name="Carol",
            last_name="Grand",
            email="carol@example.com",
            discipled_by=self.child,
        )

    def test_disciple_count(self):
        self.assertEqual(self.root.disciple_count, 1)

    def test_get_ancestors(self):
        ancestors = self.grandchild.get_ancestors()
        self.assertEqual(len(ancestors), 2)
        self.assertEqual(ancestors[0], self.child)
        self.assertEqual(ancestors[1], self.root)

    def test_deleting_discipler_sets_null(self):
        self.root.delete()
        self.child.refresh_from_db()
        self.assertIsNone(self.child.discipled_by)
