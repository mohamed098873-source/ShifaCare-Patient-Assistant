import logging

from fastapi import APIRouter, HTTPException

from app.agent.agent import run_agent
from app.agent.pending_actions import (
    confirm_pending_action,
    get_conversation_pending_actions,
    reject_pending_action,
)
from app.schemas.chat import ChatRequest, ChatResponse, ConfirmRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse)
async def chat(data: ChatRequest):
    try:
        response = await run_agent(
            question=data.message,
            conversation_id=data.conversation_id,
        )

        pending_actions = get_conversation_pending_actions(
            data.conversation_id
        )
        print("AGENT RESPONSE:", response)
        print("PENDING ACTIONS:", pending_actions)

        return ChatResponse(
            response=response,
            conversation_id=data.conversation_id,
            pending_actions=pending_actions,
        )

    except Exception as error:
        logger.exception("Chat endpoint failed")
        raise HTTPException(
            status_code=500,
            detail="The assistant encountered an unexpected error.",
        ) from error


@router.post("/confirm")
async def confirm_action(data: ConfirmRequest):
    try:
        result = await confirm_pending_action(
            action_id=data.action_id,
            conversation_id=data.conversation_id,
        )
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    except Exception as error:
        logger.exception("Confirmation endpoint failed")
        raise HTTPException(
            status_code=500,
            detail="Could not complete the requested action.",
        ) from error

@router.post("/reject")
async def reject_action(data: ConfirmRequest):
    try:
        return reject_pending_action(
            action_id=data.action_id,
            conversation_id=data.conversation_id,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error