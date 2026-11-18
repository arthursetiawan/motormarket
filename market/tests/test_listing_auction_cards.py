from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.utils import timezone

from market.models import Bid, Motorcycle
from market.services.auction import auction_countdown_label


class AuctionCountdownTests(TestCase):
    def test_ended(self):
        past = timezone.now() - timezone.timedelta(minutes=5)
        self.assertEqual(auction_countdown_label(past), "Berakhir")

    def test_minutes(self):
        soon = timezone.now() + timezone.timedelta(minutes=15)
        self.assertIn("menit", auction_countdown_label(soon))

    def test_none(self):
        self.assertEqual(auction_countdown_label(None), "Tanpa batas waktu")


class IndexAuctionCardTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user("seller", password="x")
        self.buyer = User.objects.create_user("buyer", password="x")
        self.client = Client()
        self.bike = Motorcycle.objects.create(
            title="PCX lelang",
            description="test",
            start_price=Decimal("20000000"),
            seller=self.seller,
            ends_at=timezone.now() + timezone.timedelta(hours=3),
            is_published=True,
            checklist_front=True,
            checklist_side=True,
            checklist_odometer=True,
        )

    def test_index_shows_high_bid_and_countdown(self):
        Bid.objects.create(
            motorcycle=self.bike,
            bidder=self.buyer,
            amount=Decimal("21000000"),
        )
        response = self.client.get("/market/")
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("Tawaran tertinggi", html)
        self.assertIn("21", html)  # Rp formatting includes digits
        self.assertIn("jam lagi", html)

    def test_index_start_price_without_bids(self):
        response = self.client.get("/market/")
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("Harga awal", html)
        self.assertNotIn("Tawaran tertinggi", html)