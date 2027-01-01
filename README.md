# SystemdStackBaran

Convert docker-compose.yml stacks into hardened systemd .service units or Podman Quadlet .container files.
Zero external dependencies. Zero telemetry. Python 3.10+ stdlib only.

## Features
- Parses compose services, images, restart policies, ports, volumes, env vars, and commands
- Outputs hardened systemd units (NoNewPrivileges, PrivateTmp, ProtectSystem=strict)
- Outputs Podman Quadlet .container files via --mode quadlet
- Supports both podman and docker runtimes

## Usage
    python3 systemdstackbaran.py convert docker-compose.yml --out-dir ./units
    python3 systemdstackbaran.py convert compose.yaml --out-dir ./quadlet --mode quadlet

## Tests
    python3 -m unittest discover -s tests -v

## License
MIT License - Baran Avisat (2027)
