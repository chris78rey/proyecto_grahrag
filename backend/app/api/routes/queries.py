"""Rutas de consulta GraphRAG: orquestación LangGraph end-to-end con citas (ADR-0005)."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import require_org_role
from app.db.session import get_db
from app.models import Organization, OrganizationMember, OrgRole, QueryLog, User
from app.orchestration.langgraph_flow import run_query_flow
from app.services.quotas import check_query_quota

router = APIRouter(prefix="/organizations/{organization_id}/queries", tags=["queries"])


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str | None = None
    warning: str | None = None
    citations: list[str] = []


@router.post("", response_model=QueryResponse)
def run_query(
    body: QueryRequest,
    context: tuple[User, Organization, OrganizationMember] = Depends(
        require_org_role(OrgRole.OWNER, OrgRole.ADMIN, OrgRole.MEMBER)
    ),
    db: Session = Depends(get_db),
) -> QueryResponse:
    """Ejecuta el flujo GraphRAG (pgvector → Neo4j → LLM) y registra el log con consumo."""
    user, org, _membership = context
    check_query_quota(org, db)

    result = run_query_flow(body.question, org.id)

    log = QueryLog(
        organization_id=org.id,
        user_id=user.id,
        question=body.question,
        answer=result.get("answer"),
        citations=result.get("citations"),
        warning=result.get("warning"),
    )
    db.add(log)
    db.commit()

    return QueryResponse(
        answer=result.get("answer"),
        warning=result.get("warning"),
        citations=result.get("citations", []),
    )
