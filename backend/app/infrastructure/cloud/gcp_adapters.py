from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class GcpDeploymentHints:
    """Documentation-focused placeholders mapping to GCP-native services."""

    runtime: str = "Cloud Run"
    event_stream: str = "Pub/Sub"
    operational_analytics: str = "BigQuery"
    primary_database: str = "Firestore"

    def as_dict(self) -> dict[str, str]:
        return {
            "runtime": self.runtime,
            "event_stream": self.event_stream,
            "operational_analytics": self.operational_analytics,
            "primary_database": self.primary_database,
        }
