from dataclasses import dataclass
from enum import Enum
import json
import logging
from pathlib import Path
from typing import Any


DATA_FILE = Path(__file__).with_name("sample_data.json")

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

THRESHOLDS = {
    "availability": {"warning": 99.0, "critical": 98.0},
    "throughput_mbps": {"warning": 50.0, "critical": 25.0},
    "drop_rate": {"warning": 1.0, "critical": 2.0},
}


class SiteStatus(Enum):
    HEALTHY = "HEALTHY"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


@dataclass
class SiteKPI:
    site_id: str
    region: str
    availability: float
    throughput_mbps: float
    drop_rate: float

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SiteKPI":
        return cls(
            site_id=str(data["site_id"]),
            region=str(data["region"]),
            availability=float(data["availability"]),
            throughput_mbps=float(data["throughput_mbps"]),
            drop_rate=float(data["drop_rate"]),
        )


@dataclass
class SiteAssessment:
    status: SiteStatus
    issues: list[str]


def load_kpi_data(file_path: Path) -> list[SiteKPI]:
    logger.info("Loading KPI data from %s", file_path.name)

    with file_path.open("r", encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError("KPI data must be a list of site records.")

    sites = [SiteKPI.from_dict(record) for record in data]
    logger.info("Loaded %s site KPI records", len(sites))
    return sites


def score_site(site: SiteKPI) -> SiteAssessment:
    issues = []

    if site.availability < THRESHOLDS["availability"]["critical"]:
        issues.append("critical availability")
    elif site.availability < THRESHOLDS["availability"]["warning"]:
        issues.append("low availability")

    if site.throughput_mbps < THRESHOLDS["throughput_mbps"]["critical"]:
        issues.append("critical throughput")
    elif site.throughput_mbps < THRESHOLDS["throughput_mbps"]["warning"]:
        issues.append("low throughput")

    if site.drop_rate > THRESHOLDS["drop_rate"]["critical"]:
        issues.append("critical drop rate")
    elif site.drop_rate > THRESHOLDS["drop_rate"]["warning"]:
        issues.append("high drop rate")

    if any(issue.startswith("critical") for issue in issues):
        assessment = SiteAssessment(SiteStatus.CRITICAL, issues)
    elif issues:
        assessment = SiteAssessment(SiteStatus.WARNING, issues)
    else:
        assessment = SiteAssessment(SiteStatus.HEALTHY, ["no major KPI issues"])

    logger.info("Scored site %s as %s", site.site_id, assessment.status.value)
    return assessment


def build_report(sites: list[SiteKPI]) -> str:
    lines = ["Telecom KPI Health Report", "=" * 26, ""]
    status_counts = {status: 0 for status in SiteStatus}

    for site in sites:
        assessment = score_site(site)
        status_counts[assessment.status] += 1

        lines.append(f"Site: {site.site_id} - {site.region}")
        lines.append(f"Status: {assessment.status.value}")
        lines.append(f"Availability: {site.availability}%")
        lines.append(f"Throughput: {site.throughput_mbps} Mbps")
        lines.append(f"Drop Rate: {site.drop_rate}%")
        lines.append(f"Finding: {', '.join(assessment.issues)}")
        lines.append("")

    lines.append("Summary")
    lines.append("-------")
    lines.append(f"Healthy sites: {status_counts[SiteStatus.HEALTHY]}")
    lines.append(f"Warning sites: {status_counts[SiteStatus.WARNING]}")
    lines.append(f"Critical sites: {status_counts[SiteStatus.CRITICAL]}")

    return "\n".join(lines)


def main() -> None:
    try:
        sites = load_kpi_data(DATA_FILE)
        report = build_report(sites)
        print(report)
    except FileNotFoundError:
        logger.exception("KPI data file was not found")
        print(f"Error: Could not find {DATA_FILE.name}.")
    except (KeyError, TypeError, ValueError) as error:
        logger.exception("KPI data is invalid")
        print(f"Error: Invalid KPI data. {error}")


if __name__ == "__main__":
    main()
