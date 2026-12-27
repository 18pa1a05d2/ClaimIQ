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
checkpointer = InMemorySaver()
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

        #3. Define Execution Sequence
        workflow.add_edge(START, "document_extraction")
        workflow.add_edge("document_extraction","eligibility")
        workflow.add_edge("eligibility","eligibility_human_review")
        workflow.add_edge("eligibility_human_review", "fraud_detection")
        workflow.add_edge("fraud_detection","fraud_human_review")
        workflow.add_edge("fraud_human_review","claim_assessment")
        workflow.add_edge("claim_assessment", END)

        #4. Compile graph
        self.app = workflow.compile(checkpointer=checkpointer)

    def execute(self, intial_state: ClaimState, config):
        return self.app.invoke(intial_state, config=config)
    
    def resume(self, human_response, config):
        return self.app.invoke(
            Command(resume=human_response),
            config=config
    )

