import json
from pathlib import Path
from datetime import datetime

VAULT_NAME = "Petal Compendium"

class PetalCompendiumVault:
    def __init__(self, root: Path = None):
        self.root = root or Path(__file__).resolve().parent
        self.instance_metadata_path = self.root / "petal_instance.json"
        self.build_log_path = self.root / "build-log.md"
        self.readme_path = self.root / "README.md"
        self._ensure_instance()

    def _ensure_instance(self):
        if not self.instance_metadata_path.exists():
            self.instance_metadata_path.write_text(
                json.dumps(
                    {
                        "name": VAULT_NAME,
                        "created_at": datetime.utcnow().isoformat() + "Z",
                        "description": "AI instance vault for the Petal Compendium.",
                        "status": "initialized",
                        "last_updated": datetime.utcnow().isoformat() + "Z",
                    },
                    indent=2,
                )
            )

    def get_metadata(self) -> dict:
        return json.loads(self.instance_metadata_path.read_text())

    def update_metadata(self, **updates) -> dict:
        metadata = self.get_metadata()
        metadata.update(updates)
        metadata["last_updated"] = datetime.utcnow().isoformat() + "Z"
        self.instance_metadata_path.write_text(json.dumps(metadata, indent=2))
        return metadata

    def read_build_log(self) -> str:
        return self.build_log_path.read_text() if self.build_log_path.exists() else ""

    def append_build_log(self, message: str) -> None:
        timestamp = datetime.utcnow().isoformat() + "Z"
        self.build_log_path.write_text(self.read_build_log() + f"\n- [{timestamp}] {message}\n")

    def status(self) -> dict:
        metadata = self.get_metadata()
        return {
            "vault_name": metadata.get("name"),
            "status": metadata.get("status"),
            "created_at": metadata.get("created_at"),
            "last_updated": metadata.get("last_updated"),
            "build_log_entries": self.read_build_log().count("- ["),
        }

    def mark_active(self) -> dict:
        return self.update_metadata(status="active")

    def mark_paused(self) -> dict:
        return self.update_metadata(status="paused")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Petal Compendium AI Vault Instance")
    parser.add_argument("command", choices=["status", "activate", "pause", "log", "metadata"], help="Command to execute")
    parser.add_argument("message", nargs="?", help="Optional message for log command")
    args = parser.parse_args()

    vault = PetalCompendiumVault()

    if args.command == "status":
        print(json.dumps(vault.status(), indent=2))
    elif args.command == "activate":
        print(json.dumps(vault.mark_active(), indent=2))
    elif args.command == "pause":
        print(json.dumps(vault.mark_paused(), indent=2))
    elif args.command == "log":
        if not args.message:
            raise SystemExit("A log message is required for the log command.")
        vault.append_build_log(args.message)
        print("Log entry added.")
    elif args.command == "metadata":
        print(json.dumps(vault.get_metadata(), indent=2))


if __name__ == "__main__":
    main()
