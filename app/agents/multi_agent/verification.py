import json
import logging

from functools import lru_cache

from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from app.core.config import settings

from app.agents.llm import get_llm

from app.agents.multi_agent.state import (
    MultiAgentState
)

from app.agents.multi_agent.schemas import (
    AnalysisResult,
    VerificationAssessment,
    VerificationResult
)

from app.agents.multi_agent.prompts import (
    VERIFICATION_AGENT_PROMPT
)

from app.agents.multi_agent.verification_context import (
    build_verification_context
)

from app.agents.multi_agent.verification_policy import (
    validate_assessment,
    build_verification_result
)


logger = logging.getLogger(__name__)


class VerificationGenerationError(Exception):
    pass


@lru_cache(maxsize=1)
def get_verification_llm():

    return get_llm().with_structured_output(
        VerificationAssessment
    )

def generate_verification(
    state: MultiAgentState,
    model=None
) -> VerificationResult:

    if state.get("analysis") is None:

        raise VerificationGenerationError(
            "No analysis available."
        )

    analysis = AnalysisResult.model_validate(
        state["analysis"]
    )

    evidence = state.get("evidence", [])

    context = json.loads(
        build_verification_context(state)
    )

    validation_errors = []

    for attempt in range(
        settings.MAX_VERIFICATION_ATTEMPTS
    ):

        attempt_context = {

            **context,

            "validation_errors": validation_errors
        }

        messages = [

            SystemMessage(
                content=VERIFICATION_AGENT_PROMPT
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
                else get_verification_llm()
            )

            assessment = llm.invoke(messages)

            if not isinstance(
                assessment,
                VerificationAssessment
            ):

                raise ValueError(
                    "Invalid verification output."
                )

            validation_errors = validate_assessment(
                analysis,
                assessment
            )

            if validation_errors:

                logger.warning(
                    "Verification validation failed: %s",
                    validation_errors
                )

                continue

            result = build_verification_result(

                analysis=analysis,

                assessment=assessment,

                evidence=evidence
            )

            logger.info(

                "Verification completed: "
                "approved=%s groundedness=%s attempt=%s",

                result.approved,

                result.groundedness_score,

                attempt + 1
            )

            return result

        except Exception:

            logger.exception(
                "Verification generation failed."
            )

            validation_errors = [
                "Return a complete and valid "
                "VerificationAssessment."
            ]

    raise VerificationGenerationError(
        "Verification attempts exhausted."
    )

def verification_node(
    state: MultiAgentState
) -> dict:

    updates = {

        "verification_attempts": (
            state.get("verification_attempts", 0) + 1
        ),

        "verification_error": ""
    }

    try:

        result = generate_verification(state)

        return {

            **updates,

            "verification": result.model_dump(
                mode="json"
            ),

            "verification_status": (
                "approved"
                if result.approved
                else "rejected"
            ),

            "completed_agents": list(
                dict.fromkeys(
                    state.get("completed_agents", [])
                    + ["verification"]
                )
            )
        }

    except Exception:

        logger.exception(
            "Verification node execution failed."
        )

        return {

            **updates,

            "verification": None,

            "verification_status": "failed",

            "verification_error": (
                "Unable to verify analysis."
            )
        }