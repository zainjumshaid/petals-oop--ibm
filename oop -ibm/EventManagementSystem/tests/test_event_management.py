import unittest

import app as vercel_entrypoint
from backend import app as app_module
from backend.event_manager import EventManager
from backend.sample_data import create_sample_events


class EventManagementApiTests(unittest.TestCase):
    def setUp(self):
        self.previous_manager = app_module.manager
        app_module.manager = EventManager(create_sample_events())
        self.client = app_module.app.test_client()

    def tearDown(self):
        app_module.manager = self.previous_manager

    def booking_payload(self, tickets=2):
        return {
            "event_id": "E001",
            "name": "Jamie Rose",
            "email": "jamie@example.com",
            "phone": "+1 555 123 4567",
            "tickets": tickets,
        }

    def test_event_list_search_filter_and_detail(self):
        response = self.client.get("/api/events")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["count"], 12)
        self.assertEqual(self.client.get("/api/events/search?q=Bloom").get_json()["count"], 1)
        self.assertEqual(self.client.get("/api/events?category=Workshop").get_json()["count"], 2)
        self.assertEqual(self.client.get("/api/events/E001").status_code, 200)
        self.assertEqual(self.client.get("/api/events/missing").status_code, 404)

    def test_booking_updates_total_and_seats_then_cancel_restores_them(self):
        initial = self.client.get("/api/events/E001").get_json()["event"]["available_seats"]
        response = self.client.post("/api/bookings", json=self.booking_payload())
        self.assertEqual(response.status_code, 201)
        booking = response.get_json()["booking"]
        self.assertEqual(booking["total_price"], 84)
        self.assertEqual(self.client.get("/api/events/E001").get_json()["event"]["available_seats"], initial - 2)
        cancelled = self.client.delete(f"/api/bookings/{booking['id']}")
        self.assertEqual(cancelled.status_code, 200)
        self.assertEqual(cancelled.get_json()["booking"]["status"], "Cancelled")
        self.assertEqual(self.client.get("/api/events/E001").get_json()["event"]["available_seats"], initial)

    def test_invalid_input_and_insufficient_seats_are_rejected(self):
        invalid = self.booking_payload()
        invalid["email"] = "not-an-email"
        self.assertEqual(self.client.post("/api/bookings", json=invalid).status_code, 400)
        self.assertEqual(self.client.post("/api/bookings", json=self.booking_payload(11)).status_code, 400)
        self.assertEqual(self.client.post("/api/bookings", data="{}", content_type="text/plain").status_code, 415)

        event = app_module.manager.get_event("E005")
        event.available_seats = 3
        response = self.client.post("/api/bookings", json={**self.booking_payload(), "event_id": "E005", "tickets": 4})
        self.assertEqual(response.status_code, 400)
        self.assertIn("Only 3 seats", response.get_json()["error"])

    def test_frontend_routes_are_served(self):
        for path in ("/", "/events", "/booking", "/my-bookings"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn("text/html", response.content_type)
                response.close()

    def test_vercel_entrypoint_and_frontend_assets(self):
        self.assertIs(vercel_entrypoint.app, app_module.app)

        for path, content_type in (
            ("/css/style.css", "text/css"),
            ("/js/script.js", "text/javascript"),
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(content_type, response.content_type)
                self.assertTrue(response.data)


if __name__ == "__main__":
    unittest.main()
