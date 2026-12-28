UNWIND $events AS e
MERGE (c:PlaneoCrew {org:e.org, name:e.crew})
MERGE (t:PlaneoTicket {org:e.org, crew:e.crew, ticket:e.ticket})
MERGE (o:PlaneoObservation {org:e.org, crew:e.crew, id:e.id})
SET o.text=e.text, o.source=e.source, o.owner=e.owner
MERGE (c)-[:OWNS]->(t)
MERGE (t)-[:SUPPORTED_BY]->(o)
