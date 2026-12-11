import asyncio
import os
import sys
import uuid
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

import backend_client as backend
from investigator import EXPECTED_STATE
from investigator import build_graph as build_investigator

ROOT = Path(__file__).resolve().parent.parent


class State(TypedDict, total=False):
    status: str
    health: str
    logs: str
    runbooks: list[str]
    diagnosis: dict
    approved: bool
    result: str
    repaired: bool


def is_healthy(status: str, health: str) -> bool:
    return status.count("running") == 4 and health.count("200") == 2


def build_graph(session: ClientSession):
    async def call(name: str, args: dict | None = None) -> str:
        result = await session.call_tool(name, args or {})
        return result.content[0].text

    def after_investigation(state: State):
        diagnosis = state.get("diagnosis")
        if diagnosis is None:
            return END  # tout va bien, rien à faire
        return "approve" if diagnosis["incident"] in EXPECTED_STATE else "manual"

    def approve(state: State):
        diagnosis = state["diagnosis"]
        decision = interrupt({
            "incident": diagnosis["incident"],
            "evidence": diagnosis["evidence"],
            "action": f"apply_fix({diagnosis['incident']})",
        })
        return {"approved": decision is True}

    async def repair(state: State):
        incident = state["diagnosis"]["incident"]
        output = await call("apply_fix", {"incident": incident})
        for _ in range(10):
            status = await call("service_status")
            health = await call("check_health")
            if is_healthy(status, health):
                return {"result": f"Réparé et vérifié. {output}", "repaired": True}
            await asyncio.sleep(2)
        return {"result": f"{output} MAIS le système n'est pas rétabli : intervention humaine requise", "repaired": False}

    def manual(state: State):
        return {"result": "Aucune réparation automatique prévue : intervention humaine requise"}

    def rejected(state: State):
        return {"result": "Réparation refusée : rien n'a été modifié"}

    graph = StateGraph(State)
    graph.add_node("investigate", build_investigator(session))
    graph.add_node("approve", approve)
    graph.add_node("repair", repair)
    graph.add_node("manual", manual)
    graph.add_node("rejected", rejected)
    graph.add_edge(START, "investigate")
    graph.add_conditional_edges("investigate", after_investigation, ["approve", "manual", END])
    graph.add_conditional_edges(
        "approve", lambda s: "repair" if s["approved"] else "rejected", ["repair", "rejected"])
    for node in ("repair", "manual", "rejected"):
        graph.add_edge(node, END)
    return graph.compile(checkpointer=InMemorySaver())


def record(action, *args):
    """Enregistre dans l'API .NET. Si elle est arrêtée, la réparation continue quand même."""
    try:
        return action(*args)
    except (OSError, ValueError) as error:
        print(f"⚠️  API .NET indisponible, rien n'est enregistré ({error})")
        return None


async def main():
    params = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "mcp_server" / "server.py")],
        env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            graph = build_graph(session)
            config = {"configurable": {"thread_id": str(uuid.uuid4())}}

            state = await graph.ainvoke({}, config)
            snapshot = await graph.aget_state(config)
            incident_id = None

            if snapshot.next:
                request = snapshot.tasks[0].interrupts[0].value
                print("\n=== DEMANDE D'APPROBATION ===")
                print("Incident :", request["incident"])
                print("Preuves  :", request["evidence"])
                print("Action   :", request["action"])

                incident_id = record(backend.create_incident,
                                    f"Incident {request['incident']}",
                                     request["incident"], request["evidence"])
                if incident_id:
                    record(backend.set_status, incident_id, "AwaitingApproval")

                answer = await asyncio.to_thread(input, "Approuver ? (oui/non) : ")
                approved = answer.strip().lower() == "oui"
                state = await graph.ainvoke(Command(resume=approved), config)

                if incident_id:
                    if not approved:
                        record(backend.set_status, incident_id, "Rejected", state["result"])
                    elif state["result"].startswith("Réparé et vérifié"):
                        record(backend.set_status, incident_id, "Resolved", state["result"])
                    else:
                        print("⚠️  L'incident reste en AwaitingApproval : le système n'est pas rétabli.")
            elif state.get("diagnosis"):
                diagnosis = state["diagnosis"]
                record(backend.create_incident,
                       f"Incident {diagnosis['incident']}",
                       diagnosis["incident"], diagnosis["evidence"])

            print("\n" + state.get("result", "Tout va bien"))


if __name__ == "__main__":
    asyncio.run(main())