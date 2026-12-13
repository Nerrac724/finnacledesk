"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """No inputs: the tool takes no arguments."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get expense claims for the authenticated employee.

    This tool takes no input. It returns the expense claims of the employee who is asking,
    sorted newest first (by submission date).

    Returns: a JSON list of expense claim objects. Each claim has these fields:
    - claim_id: the claim's unique ID, for example "EXP-0033"
    - employee_id: the employee who submitted the claim, for example "E017"
    - expense_date: date of the expense in YYYY-MM-DD format, for example "2026-12-07"
    - vendor: where the expense was incurred, for example "The Bay Leaf"
    - category: expense type, for example "client_entertainment"
    - amount: expense amount in rupees as a plain number, for example 4200
    - status: claim status, for example "pending" or "approved"
    - decided_by: who approved or rejected the claim, for example "AUTO-001" (empty string if pending)
    - submitted_on: date the claim was submitted in YYYY-MM-DD format, for example "2026-12-08"

    The list is sorted by submitted_on descending, so the most recently submitted claim is first.
    If the employee has no claims, returns an empty list [].
    """
    # Step 4: Extract and validate the asker_id
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("Missing asker_id in request meta")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read and parse the CSV file
    claims_file = Path("data/expense_claims.csv")
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter claims for the asker
    my_claims = [row for row in all_claims if row["employee_id"] == asker_id]
    
    # Step 7: Sort claims newest first
    sorted_claims = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 8: Convert numeric fields
    result = []
    for claim in sorted_claims:
        claim_dict = {
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),
            "status": claim["status"],
            "decided_by": claim["decided_by"],
            "submitted_on": claim["submitted_on"],
        }
        result.append(claim_dict)
    
    # Step 9: Return the result as JSON
    return json.dumps(result, ensure_ascii=False)

