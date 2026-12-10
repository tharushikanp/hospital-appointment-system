import os, tempfile, unittest
os.environ["HOSPITAL_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
from app import app  # noqa: E402


class FlowTest(unittest.TestCase):
    def test_full_flow(self):
        c = app.test_client()
        c.post("/register", data={"name": "Nimal", "email": "n@x.com", "password": "secret1"})
        c.post("/login", data={"email": "n@x.com", "password": "secret1"})
        b = {"doctor": "1", "date": "2099-01-01", "time": "09:00", "reason": "checkup"}
        self.assertIn(b"requested", c.post("/book", data=b, follow_redirects=True).data)
        self.assertIn(b"just taken", c.post("/book", data=b, follow_redirects=True).data)
        c.get("/logout")
        c.post("/login", data={"email": "silva@hospital.local", "password": "doctor123"})
        self.assertIn(b"confirmed", c.post("/status/1/Confirmed", follow_redirects=True).data)


if __name__ == "__main__":
    unittest.main()
