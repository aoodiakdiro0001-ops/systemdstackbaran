import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import systemdstackbaran as ss


SAMPLE_COMPOSE = """services:
  caddy:
    image: caddy:2.8
    restart: unless-stopped
    ports:
      - "127.0.0.1:8080:80"
    volumes:
      - ./Caddyfile:/etc/caddy/Caddyfile:ro
    environment:
      - SITE_DOMAIN=example.com
  worker:
    image: python:3.12-slim
    command: python -m worker
"""


class TestSystemdStackBaran(unittest.TestCase):
    def test_parse_compose_services(self):
        svcs = ss.parse_compose_services(SAMPLE_COMPOSE)
        self.assertEqual(len(svcs), 2)
        self.assertEqual(svcs[0]["name"], "caddy")
        self.assertEqual(svcs[0]["restart"], "always")
        self.assertEqual(svcs[0]["ports"], ["127.0.0.1:8080:80"])
        self.assertEqual(svcs[1]["command"], "python -m worker")

    def test_render_systemd_service_hardened(self):
        svc = ss.parse_compose_services(SAMPLE_COMPOSE)[0]
        unit = ss.render_systemd_unit(svc, runtime="podman", harden=True)
        self.assertIn("NoNewPrivileges=true", unit)
        self.assertIn("PrivateTmp=true", unit)
        self.assertIn("ExecStart=/usr/bin/podman run", unit)
        self.assertIn("-p 127.0.0.1:8080:80", unit)

    def test_generate_quadlet_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfile = root / "compose.yml"
            cfile.write_text(SAMPLE_COMPOSE, encoding="utf-8")
            out_dir = root / "units"
            files = ss.generate_stack(cfile, out_dir, mode="quadlet")
            self.assertEqual(len(files), 2)
            caddy_txt = (out_dir / "caddy.container").read_text(encoding="utf-8")
            self.assertIn("[Container]", caddy_txt)
            self.assertIn("PublishPort=127.0.0.1:8080:80", caddy_txt)
            self.assertIn("Environment=SITE_DOMAIN=example.com", caddy_txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
