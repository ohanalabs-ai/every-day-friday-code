import { crews, edges, type Crew, type RecordEdge } from "./crew.js";

export type Graph = { source: "fixture" | "neo4j"; rows: RecordEdge[] };
type Reader = (id: Crew) => Promise<RecordEdge[]>;
let read: Reader | undefined;
export function installReader(reader: Reader | undefined) {
  read = reader;
}
export async function graphFor(id: Crew): Promise<Graph> {
  if (!Object.hasOwn(crews, id)) throw Error("Unknown crew");
  if (!read) return { source: "fixture", rows: edges(id) };
  const rows = await read(id);
  const expected = edges(id);
  // The lab has a fixed public dataset. Fail closed on missing, reordered or foreign records.
  if (rows.length !== expected.length || rows.some((r, i) => Object.entries(expected[i]).some(([k, v]) => r[k as keyof RecordEdge] !== v)))
    throw Error("Incomplete graph");
  return { source: "neo4j", rows };
}

/** Only the disposable lab launcher constructs this adapter. No URL, secret or Cypher comes from a request. */
export function localDatabase(port: number, password: string) {
  if (!Number.isInteger(port) || port < 1 || port > 65535) throw Error("Invalid port");
  async function query(statement: string, id: Crew, rows: RecordEdge[] = []) {
    const response = await fetch(`http://127.0.0.1:${port}/db/neo4j/tx/commit`, {
      method: "POST",
      redirect: "error",
      signal: AbortSignal.timeout(6000),
      headers: { "content-type": "application/json", authorization: "Basic " + Buffer.from("neo4j:" + password).toString("base64") },
      body: JSON.stringify({
        statements: [{ statement, parameters: { scope: "planeo.dev/" + crews[id].name + "/" + crews[id].ticket, rows } }],
      }),
    });
    if (!response.ok) throw Error("Graph unavailable");
    const body = (await response.json()) as { errors: unknown[]; results: { data: { row: [RecordEdge] }[] }[] };
    if (body.errors.length) throw Error("Graph transaction failed");
    return body.results[0].data.map((x) => x.row[0]);
  }
  return {
    seed: (id: Crew) =>
      query(
        `UNWIND $rows AS row
 MERGE (a:PlaneoSample {scope:$scope,name:row.from})
 MERGE (b:PlaneoSample {scope:$scope,name:row.to})
 MERGE (a)-[r:STEP {position:row.position}]->(b)
 SET r.relation=row.relation,r.source=row.source`,
        id,
        edges(id),
      ),
    read: (id: Crew) =>
      query(
        `MATCH (a:PlaneoSample {scope:$scope})-[r:STEP]->(b:PlaneoSample {scope:$scope})
 RETURN {from:a.name,to:b.name,position:r.position,relation:r.relation,source:r.source} ORDER BY r.position`,
        id,
      ),
  };
}
