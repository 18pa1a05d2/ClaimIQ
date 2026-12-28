from langgraph.graph import StateGraph, START, END
from app.workflows.claim_state import ClaimState

from app.workflows.nodes.document_extraction_node import document_extraction_node
from app.workflows.nodes.eligibility_assessment_node import eligibility_node
from app.workflows.nodes.fraud_detection_node import fraud_detection_node
from app.workflows.nodes.claim_assessment_node import claim_assessment_node
from app.workflows.nodes.eligibility_huma_review_node import eligibility_human_review_node
from app.workflows.nodes.fraud_human_review_node import fraud_human_review_node
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command
from app.workflows.nodes.input_guardrail_node import input_guardrail_node
from app.workflows.nodes.output_guardrail_node import output_guardrail_node
checkpointer = InMemorySaver()
def check_eligibility_review(state: ClaimState):


    eligibility_result = state["eligibility_result"]
    print(f"eliginility Result : {eligibility_result}")

    status = eligibility_result["generated_response"]["eligibility_status"]

    print("Eligibility keys:", eligibility_result.keys())
    print("Eligibility status:", status)

    if status in ["PENDING_REVIEW", "INSUFFICIENT_INFORMATION"]:
        return "eligibility_human_review"

    return "fraud_detection"

def check_fraud_review(state: ClaimState):

    fraud_result = state["fraud_result"]

    status = fraud_result["fraud_status"]

    if status in [
        "SUSPICIOUS",
        "REQUIRES_INVESTIGATION",
        "INSUFFICIENT_INFORMATION"
    ]:
        return "fraud_human_review"

    elif status == "NO_SIGNIFICANT_INDICATORS":
        return "claim_assessment"

    return "fraud_human_review"

def check_fraud_human_response(state: ClaimState):

    decision = state["fraud_human_review"]["decision"]

    if decision == "APPROVED":
        return "claim_assessment"

    return "end"

def route_after_input_guardrail(state):

    if state["guardrail_status"] == "FAILED":
        return "end"

    return "document_extraction"

def route_after_output_guardrail(state: ClaimState):

    if state.get("output_guardrail_status") == "FAILED":
        return "review"

    return "end"
class ClaimWorkFlow:
    def __init__(self):
        #1. Intialize graph
        workflow = StateGraph(ClaimState)

        #2. Register nodes
        workflow.add_node("document_extraction", document_extraction_node)
        workflow.add_node("eligibility", eligibility_node)
        workflow.add_node("fraud_detection", fraud_detection_node)
        workflow.add_node("claim_assessment", claim_assessment_node)
        workflow.add_node("eligibility_human_review",eligibility_human_review_node)
        workflow.add_node("fraud_human_review",fraud_human_review_node)
        workflow.add_node("input_guardrail", input_guardrail_node)
        workflow.add_node("output_guardrail", output_guardrail_node)

        #3. Define Execution Sequence
        workflow.add_edge(START, "input_guardrail")
        workflow.add_conditional_edges("input_guardrail", route_after_input_guardrail,
                {
                    "document_extraction": "document_extraction",
                    "end": END
                })
        workflow.add_edge("document_extraction","eligibility")
        workflow.add_conditional_edges(
            "eligibility",
            check_eligibility_review,
            {
                "eligibility_human_review": "eligibility_human_review",
                "fraud_detection": "fraud_detection"
            }
        )
        workflow.add_edge("eligibility_human_review", "fraud_detection")
        workflow.add_conditional_edges(
            "fraud_detection",
            check_fraud_review,
            {
                "fraud_human_review": "fraud_human_review",
                "claim_assessment": "claim_assessment"
            }
        )
        workflow.add_conditional_edges("fraud_human_review",check_fraud_human_response,
            {
                "claim_assessment": "claim_assessment",
                "end": END
            }
        )
        workflow.add_edge("claim_assessment","output_guardrail")

        workflow.add_conditional_edges(
            "output_guardrail",
            route_after_output_guardrail,
            {
                "end": END,
                "review": END
            }
        )

        #4. Compile graph
        self.app = workflow.compile(checkpointer=checkpointer)

    def execute(self, intial_state: ClaimState, config):
        return self.app.invoke(intial_state, config=config)
    
    def resume(self, human_response, config):
        return self.app.invoke(
            Command(resume=human_response),
            config=config
    )

