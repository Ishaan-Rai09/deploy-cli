from __future__ import annotations


def scan_dependency_file(file_name: str) -> list[str]:
    findings: list[str] = []
    lowered = file_name.lower()
    if "requirements" in lowered:
        findings.append("Dependency file detected for scan.")
    return findings
