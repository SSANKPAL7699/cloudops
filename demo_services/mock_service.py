import asyncio

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Literal


app = FastAPI(title="CloudOps Demo Service")

state = {"mode": "healthy"}


class ServiceMode(BaseModel):
    mode: Literal["healthy", "slow", "failure"]


@app.get("/health")
async def health():
    if state["mode"] == "failure":
        raise HTTPException(
            status_code=503,
            detail="Service unavailable",
        )

    if state["mode"] == "slow":
        await asyncio.sleep(2)

    return {
        "status": "healthy",
        "mode": state["mode"],
    }


@app.put("/mode")
async def change_mode(payload: ServiceMode):
    state["mode"] = payload.mode
    return state


@app.get("/mode")
async def get_mode():
    return state
