import { EngineMark } from "../BrandMarks.js";
import type { Cloud } from "../../cockpit/crew.js";
import "./routes.css";
export function claudeCloud(provider?: string): Cloud | undefined {
  switch (provider) {
    case "Bedrock":
    case "AWS":
      return "AWS";
    case "Vertex":
      return "Google";
    case "Foundry":
      return "Azure";
  }
}
export function RouteMark({
  tool,
  cloud,
  large = false,
  sample = false,
}: {
  tool: "claude" | "codex";
  cloud?: Cloud;
  large?: boolean;
  sample?: boolean;
}) {
  const text = (sample ? "Sample · " : "") + (tool === "claude" ? "Claude Code" : "Codex") + (cloud ? " via " + cloud : "");
  return (
    <span role="img" className={"pc-route" + (large ? " pc-big" : "")} data-cloud={cloud} aria-label={text} title={text}>
      <EngineMark tool={tool} size={large ? 36 : 22} />
      {cloud && (
        <span aria-hidden className="pc-provider">
          {cloud}
        </span>
      )}
    </span>
  );
}
