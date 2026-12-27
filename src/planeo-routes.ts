/** Safe to display. This contract never carries a path, account, model name or token. */
export type Cloud = "AWS" | "Google" | "Azure";
export type PilotMode = "local" | "enterprise";
export type RouteChoice = { mode: PilotMode; useSessionFile: boolean };
export interface RouteView {
  preview: boolean;
  active: RouteChoice;
  next: RouteChoice;
  sessionFileAvailable: boolean;
  claude?: Cloud;
  codex?: Cloud;
}

export function cloudFor(provider?: string): Cloud | undefined {
  switch (provider) {
    case "Bedrock":
    case "AWS":
    case "amazon-bedrock":
    case "amazon-bedrock-runtime":
      return "AWS";
    case "Vertex":
    case "gcp":
      return "Google";
    case "Foundry":
    case "azure":
      return "Azure";
  }
}
export interface RemoteAgent {
  name: string;
  crew: string;
  ticket: string;
  agent: string;
}
export interface RemoteReply {
  agent: string;
  ticket: string;
  messageId: string;
  contextId: string;
  taskId: string;
  state: string;
  text: string;
}
export interface RouteView {
  remote?: RemoteAgent[];
  stub?: boolean;
}
