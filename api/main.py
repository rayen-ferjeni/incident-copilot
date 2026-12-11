import os
import sys
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from langgraph.types import Command
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "agents"))
from copilot import build_graph  # noqa: E402


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Le serveur MCP est lancé une fois au démarrage et reste ouvert.
    params = StdioServerParameters(
        command=sys.executable, args=[str(ROOT / "mcp_server" / "server.py")],
        env=dict(os.environ))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            app.state.graph = build_graph(session)
            yield


app = FastAPI(title="Incident Copilot : API du cerveau", lifespan=lifespan)


class Decision(BaseModel):
    approved: bool


async def view(thread_id: str, values: dict):
    graph = app.state.graph
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = await graph.aget_state(config)
    if snapshot.next:  # le graphe attend l'approbation
        request = snapshot.tasks[0].interrupts[0].value
        return {"id": thread_id, "status": "awaiting_approval",
                "diagnosis": request["incident"], "evidence": request["evidence"],
                "action": request["action"], "result": None, "repaired": False}
    diagnosis = values.get("diagnosis")
    return {"id": thread_id,
            "status": "healthy" if diagnosis is None else "done",
            "diagnosis": diagnosis["incident"] if diagnosis else None,
            "evidence": diagnosis["evidence"] if diagnosis else None,
            "action": None, "result": values.get("result"),
            "repaired": bool(values.get("repaired"))}


@app.post("/investigations")
async def start():
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    values = await app.state.graph.ainvoke({}, config)
    return await view(thread_id, values)


@app.post("/investigations/{thread_id}/decision")
async def decide(thread_id: str, body: Decision):
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = await app.state.graph.aget_state(config)
    if not snapshot.next:
        raise HTTPException(409, "Aucune approbation en attente pour cette enquête")
    values = await app.state.graph.ainvoke(Command(resume=body.approved), config)
    return await view(thread_id, values)


@app.get("/investigations/{thread_id}")
async def read(thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    snapshot = await app.state.graph.aget_state(config)
    if not snapshot.values:
        raise HTTPException(404, "Enquête inconnue")
    return await view(thread_id, snapshot.values)