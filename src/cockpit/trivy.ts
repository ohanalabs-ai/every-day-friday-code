// Narrow, display-only import. No paths, descriptions or links from the report reach the UI.
export interface Finding {
  id: string;
  severity: string;
  pkg: string;
  version: string;
}
const levels = ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"];
export function parseTrivy(data: unknown): Finding[] {
  const results = (data as { Results?: unknown })?.Results;
  if (!Array.isArray(results)) throw Error("Expected a Trivy JSON report with Results.");
  const rows: Finding[] = [];
  for (const result of results) {
    if (!result || typeof result !== "object" || (result.Vulnerabilities != null && !Array.isArray(result.Vulnerabilities)))
      throw Error("Invalid Trivy result.");
    for (const v of result.Vulnerabilities ?? []) {
      if (typeof v?.VulnerabilityID !== "string" || !/^CVE-[0-9]{4}-[0-9]{4,12}$/.test(v.VulnerabilityID)) continue;
      if (rows.length >= 1000) throw Error("Select a report with 1,000 or fewer CVE records.");
      rows.push({
        id: v.VulnerabilityID,
        severity: levels.includes(v.Severity) ? v.Severity : "UNKNOWN",
        pkg: typeof v.PkgName === "string" ? v.PkgName.slice(0, 90) : "Unknown",
        version: typeof v.InstalledVersion === "string" ? v.InstalledVersion.slice(0, 60) : "Unknown",
      });
    }
  }
  return rows.sort((a, b) => levels.indexOf(a.severity) - levels.indexOf(b.severity));
}
