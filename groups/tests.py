import datetime
from django.test import TestCase
from members.models import Person
from .models import Network, DiscipleshipGroup, GroupMembership


class GroupModelTest(TestCase):
    def setUp(self):
        self.leader = Person.objects.create(
            first_name="Alice", last_name="Leader", email="alice@example.com"
        )
        self.member1 = Person.objects.create(
            first_name="Bob", last_name="One", email="bob@example.com"
        )
        self.member2 = Person.objects.create(
            first_name="Carol", last_name="Two", email="carol@example.com"
        )
        self.network = Network.objects.create(
            name="Alpha Network", head=self.leader
        )
        self.group = DiscipleshipGroup.objects.create(
            name="Alpha Group 1",
            network=self.network,
            leader=self.leader,
        )

    def test_add_members(self):
        GroupMembership.objects.create(
            person=self.member1,
            group=self.group,
            date_joined=datetime.date(2024, 1, 1),
        )
        GroupMembership.objects.create(
            person=self.member2,
            group=self.group,
            date_joined=datetime.date(2024, 2, 1),
        )
        self.assertEqual(self.group.member_count, 2)

    def test_network_total_members(self):
        GroupMembership.objects.create(person=self.member1, group=self.group)
        self.assertEqual(self.network.total_members, 1)

    def test_group_count(self):
        self.assertEqual(self.network.group_count, 1)

    def test_member_count_excludes_people_who_left(self):
        GroupMembership.objects.create(person=self.member1, group=self.group)
        GroupMembership.objects.create(
            person=self.member2,
            group=self.group,
            date_joined=datetime.date(2024, 1, 1),
            date_left=datetime.date(2024, 6, 1),
        )
        self.assertEqual(self.group.member_count, 1)
        self.assertEqual(self.network.total_members, 1)

    def test_network_total_counts_person_once_across_groups(self):
        group2 = DiscipleshipGroup.objects.create(
            name="Alpha Group 2", network=self.network, leader=self.leader
        )
        GroupMembership.objects.create(person=self.member1, group=self.group)
        GroupMembership.objects.create(person=self.member1, group=group2)
        self.assertEqual(self.network.total_members, 1)
