from django.test import SimpleTestCase

from ml.listing_quality import assess_auction_listing

FULL_CHECKLIST = {f"checklist_{k}": True for k in ("front", "side", "odometer", "engine", "surat")}


class ListingQualityTests(SimpleTestCase):
    def test_ready_listing_with_reasonable_reserve(self):
        report = assess_auction_listing(
            make="Honda",
            model_name="PCX 160",
            year=2022,
            mileage_km=12000,
            condition="good",
            city="Jakarta",
            owners_count=1,
            start_price=28_000_000,
            predicted_price=30_000_000,
            deal_score=6.0,
            has_image=True,
            description="PCX 160 single owner, full service history Jakarta.",
            stnk_status="lengkap",
            bpkb_status="ada",
            pajak_mati=False,
            plate_number="B 1234 AB",
            tax_valid_through=2026,
            condition_grade="A",
            known_flaws="",
            has_reserve=True,
            reserve_price=29_400_000,
            checklist=FULL_CHECKLIST,
        )
        self.assertEqual(report.label, "ready")
        self.assertGreaterEqual(report.quality_score, 78)
        self.assertIsNotNone(report.reserve_hint_idr)
        self.assertLess(report.reserve_hint_idr, 30_000_000)
        codes = {f.code for f in report.flags}
        self.assertNotIn("reserve_stretch", codes)

    def test_reserve_stretch_downgrades_label(self):
        report = assess_auction_listing(
            make="Yamaha",
            model_name="NMAX",
            year=2021,
            mileage_km=18000,
            condition="good",
            city="Surabaya",
            owners_count=1,
            start_price=24_000_000,
            predicted_price=23_000_000,
            deal_score=-4.0,
            has_image=True,
            description="NMAX connected single owner Surabaya.",
            stnk_status="lengkap",
            bpkb_status="ada",
            condition_grade="B",
            known_flaws="Baret kecil body kanan.",
            has_reserve=True,
            reserve_price=26_500_000,
            checklist=FULL_CHECKLIST,
        )
        codes = {f.code for f in report.flags}
        self.assertIn("reserve_stretch", codes)
        self.assertIn(report.label, ("tune", "risk"))

    def test_incomplete_checklist_flags(self):
        partial = {**FULL_CHECKLIST, "checklist_odometer": False, "checklist_surat": False}
        report = assess_auction_listing(
            make="Honda",
            model_name="Vario 125",
            year=2020,
            mileage_km=22000,
            condition="fair",
            city="Bandung",
            owners_count=2,
            start_price=16_000_000,
            predicted_price=17_000_000,
            has_image=True,
            description="Vario daily use Bandung.",
            stnk_status="lengkap",
            bpkb_status="ada",
            condition_grade="B",
            known_flaws="Spion diganti non-OEM.",
            checklist=partial,
        )
        codes = {f.code for f in report.flags}
        self.assertIn("photo_checklist_incomplete", codes)

    def test_low_trust_suggests_no_reserve(self):
        report = assess_auction_listing(
            make="Honda",
            model_name="BeAT",
            year=2018,
            mileage_km=500,
            condition="good",
            city="Jakarta",
            owners_count=4,
            start_price=5_000_000,
            predicted_price=12_000_000,
            deal_score=55.0,
            has_image=False,
            description="murah",
            stnk_status="hilang",
            bpkb_status="hilang",
            pajak_mati=True,
            checklist={},
        )
        self.assertFalse(report.suggested_has_reserve)
        self.assertEqual(report.label, "risk")