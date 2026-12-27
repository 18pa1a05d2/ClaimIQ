from langgraph.graph import StateGraph, START, END
from app.workflows.claim_state import ClaimState
from app.workflows.nodes import (
    document_extraction_node,
    eligibility_assessment_node,
    fraud_detection_node,
    claim_assessment_node
)

from app.workflows.nodes.document_extraction_node import document_extraction_node
from app.workflows.nodes.eligibility_assessment_node import eligibility_node
from app.workflows.nodes.fraud_detection_node import fraud_detection_node
from app.workflows.nodes.claim_assessment_node import claim_assessment_node

class ClaimWorkFlow:
    def __init__(self):

        print(document_extraction_node)
        print(eligibility_assessment_node)
        print(fraud_detection_node)
        print(claim_assessment_node)
        #1. Intialize graph
        workflow = StateGraph(ClaimState)

        #2. Register nodes
        workflow.add_node("document_extraction", document_extraction_node)
        workflow.add_node("eligibility", eligibility_node)
        workflow.add_node("fraud_detection", fraud_detection_node)
        workflow.add_node("claim_assessment", claim_assessment_node)

        #3. Define Execution Sequence
        workflow.add_edge(START, "document_extraction")
        workflow.add_edge("document_extraction","eligibility")
        workflow.add_edge("eligibility", "fraud_detection")
        workflow.add_edge("fraud_detection","claim_assessment")
        workflow.add_edge("claim_assessment", END)

        #4. Compile graph
        self.app = workflow.compile()

    def execute(self, intial_state: ClaimState):
        return self.app.invoke(intial_state)

