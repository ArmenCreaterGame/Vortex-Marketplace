from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db_session
from app.domain.listings.votes import GameVote
from app.repos.games import GameRepository
from app.schemas.common import VoteRequest

router = APIRouter(prefix="/votes/games", tags=["votes"])


@router.post("/{game_code}", status_code=status.HTTP_202_ACCEPTED)
async def vote_game(
    game_code: str,
    payload: VoteRequest,
    session: AsyncSession = Depends(get_db_session),
) -> dict:
    game = await GameRepository(session).get_by_code(game_code)
    if not game:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Game not found")
    vote = GameVote(user_id=2, game_id=game.id, value=payload.value)
    session.add(vote)
    await session.commit()
    return {"game": game_code, "value": payload.value}
