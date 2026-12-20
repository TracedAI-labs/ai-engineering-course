"""Graph state definition for the rebooking agent."""
from langgraph.graph import MessagesState


class AgentState(MessagesState):
    turns: int
    trip_constraints: str
