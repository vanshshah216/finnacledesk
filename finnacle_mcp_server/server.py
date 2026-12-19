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


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the model cannot name an employee."""
    pass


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


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. The employee is identified from the request metadata.

    Returns: a JSON list of expense claims belonging to the employee, newest first (sorted by
    submission date descending). Each claim has these fields:
    - claim_id: the claim's unique identifier (e.g. "EXP-0033")
    - employee_id: the employee who submitted the claim
    - expense_date: date of the expense in YYYY-MM-DD format
    - vendor: where the expense was incurred
    - category: expense category (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: expense amount in rupees (numeric)
    - status: claim status (e.g. "pending", "approved")
    - decided_by: who approved/rejected the claim (may be empty for pending claims)
    - submitted_on: date the claim was submitted in YYYY-MM-DD format
    """
    # Step 4: Read and validate the asker ID
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata. Cannot determine who is asking.")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read the CSV file
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Step 6: Filter and collect claims
        all_claims = list(reader)
    
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 7: Sort claims newest first
    my_claims.sort(key=lambda c: (c["submitted_on"], c["claim_id"]), reverse=True)
    
    # Step 8: Return as JSON
    return json.dumps(my_claims, ensure_ascii=False)
