import json
import logging

from functools import lru_cache

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.core.config import settings

from app.agents.llm import get_llm

from app.agents.multi_agent.schemas import (
    AnalysisResult
)

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.prompts import (
    ANALYSIS_AGENT_PROMPT
)

from app.agents.multi_agent.analysis_context import (
    build_analysis_context
)

from app.agents.multi_agent.claim_validator import (
    validate_analysis
)


logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_analysis_llm():

    return get_llm().with_structured_output(
        AnalysisResult
    )

class AnalysisGenerationError(Exception):
    pass

def generate_analysis(
    state: MultiAgentState,
    model=None
) -> AnalysisResult:

    evidence = state.get("evidence", [])

    if not evidence:

        return AnalysisResult(

            summary="Insufficient evidence.",

            claims=[],

            conflicts=[],

            limitations=[
                "No usable evidence is available."
            ],

            sufficient_evidence=False
        )

    context = json.loads(
        build_analysis_context(state)
    )

    validation_errors = []

    previous_output = None

    for attempt in range(
        settings.MAX_ANALYSIS_ATTEMPTS
    ):

        attempt_context = {

            **context,

            "validation_errors": validation_errors,

            "previous_invalid_output": previous_output
        }

        messages = [

            SystemMessage(
                content=ANALYSIS_AGENT_PROMPT
            ),

            HumanMessage(
                content=json.dumps(
                    attempt_context,
                    ensure_ascii=False,
                    indent=2
                )
            )
        ]

        try:

            llm = (
                model
                if model is not None
                else get_analysis_llm()
            )

            result = llm.invoke(messages)

            if not isinstance(
                result, AnalysisResult
            ):

                raise ValueError(
                    "Invalid analysis output."
                )

            validation = validate_analysis(
                analysis=result,
                evidence=evidence
            )

            if validation.valid:

                logger.info(
                    "Analysis generated: claims=%s "
                    "attempt=%s",
                    len(result.claims),
                    attempt + 1
                )

                return result

            validation_errors = validation.errors

            previous_output = result.model_dump(
                mode="json"
            )

            logger.warning(
                "Analysis validation failed: %s",
                validation_errors
            )

        except Exception:

            logger.exception(
                "Analysis generation failed."
            )

            validation_errors = [
                "Previous generation failed. "
                "Return a valid AnalysisResult."
            ]

    raise AnalysisGenerationError(
        "Unable to generate a valid analysis "
        "within the allowed attempts."
    )

def analysis_node(
    state: MultiAgentState
) -> dict:

    completed_agents = state.get(
        "completed_agents", []
    )

    updates = {

        "analysis_attempts": (
            state.get("analysis_attempts", 0) + 1
        ),

        "verification": None,

        "analysis_error": ""
    }

    try:

        result = generate_analysis(state)

        return {

            **updates,

            "analysis": result.model_dump(
                mode="json"
            ),

            "analysis_status": "completed",

            "completed_agents": list(
                dict.fromkeys(
                    completed_agents + ["analysis"]
                )
            )
        }

    except Exception:

        logger.exception(
            "Analysis node execution failed."
        )

        return {

            **updates,

            "analysis": None,

            "analysis_status": "failed",

            "analysis_error": (
                "Unable to generate valid analysis."
            ),

            "verification_status": "pending",

            "verification_error": ""
        }