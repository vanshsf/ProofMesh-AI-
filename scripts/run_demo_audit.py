from __future__ import annotations

import argparse
import os
import time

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
    parser.add_argument("--workspace-id")
    parser.add_argument("--question", required=True)
    parser.add_argument("--as-of", required=True)
    args = parser.parse_args()
    with httpx.Client(base_url=args.api, timeout=120.0) as client:
        token = (
            client.post("/auth/login", json={"email": args.email, "password": args.password})
            .raise_for_status()
            .json()["access_token"]
        )
        headers = {"Authorization": f"Bearer {token}"}
        workspace_id = args.workspace_id
        if not workspace_id:
            workspaces = (
                client.get("/workspaces", headers=headers).raise_for_status().json()["items"]
            )
            workspace_id = next(
                item["id"] for item in workspaces if item["name"] == "Enterprise Vendor Selection"
            )
        audit = (
            client.post(
                "/audits",
                headers=headers,
                json={
                    "workspace_id": workspace_id,
                    "question": args.question,
                    "decision_date": args.as_of,
                    "reliability_target": 0.90,
                },
            )
            .raise_for_status()
            .json()
        )
        print(f"Audit queued: {audit['id']}")
        while True:
            report = client.get(f"/audits/{audit['id']}", headers=headers).raise_for_status().json()
            print(f"Status: {report['status']}")
            if report["status"] in {"released", "needs_review", "failed"}:
                print(report)
                break
            time.sleep(5)


if __name__ == "__main__":
    main()
