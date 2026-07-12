from __future__ import annotations

import argparse
import os
from pathlib import Path

import httpx


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default=os.getenv("PROOFMESH_API", "http://localhost:8080/api/v1"))
    parser.add_argument("--email", default=os.getenv("PROOFMESH_EMAIL", "vansh@example.com"))
    parser.add_argument(
        "--password",
        default=os.getenv("PROOFMESH_PASSWORD"),
        required=os.getenv("PROOFMESH_PASSWORD") is None,
    )
    args = parser.parse_args()

    with httpx.Client(base_url=args.api, timeout=180.0) as client:
        login = client.post("/auth/login", json={"email": args.email, "password": args.password})
        login.raise_for_status()
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
        workspace_response = client.post(
            "/workspaces",
            headers=headers,
            json={
                "name": "Enterprise Vendor Selection",
                "description": (
                    "Synthetic multimodal evidence pack created for the ProofMesh demonstration."
                ),
                "retention_days": 365,
            },
        )
        if workspace_response.status_code == 409:
            workspace = next(
                item
                for item in client.get("/workspaces", headers=headers).json()["items"]
                if item["name"] == "Enterprise Vendor Selection"
            )
        else:
            workspace_response.raise_for_status()
            workspace = workspace_response.json()
        print(f"Workspace: {workspace['id']}")

        for path in sorted(Path("demo/documents").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            valid_from = None
            valid_until = None
            publication_date = None
            for line in text.splitlines():
                lower = line.lower()
                value = line.split(":", 1)[1].strip() if ":" in line else ""
                if lower.startswith(("published:", "publication date:")):
                    publication_date = value
                elif lower.startswith(("effective from:", "valid from:")):
                    valid_from = value
                elif lower.startswith("valid until:"):
                    valid_until = value
            files = {"file": (path.name, path.read_bytes(), "text/markdown")}
            data = {
                "workspace_id": workspace["id"],
                "logical_name": path.stem.replace("-", " ").title(),
            }
            if publication_date:
                data["publication_date"] = publication_date
            if valid_from:
                data["valid_from"] = valid_from
            if valid_until:
                data["valid_until"] = valid_until
            response = client.post("/documents/upload", headers=headers, data=data, files=files)
            response.raise_for_status()
            print(f"Queued {path.name}: {response.json()['id']}")


if __name__ == "__main__":
    main()
