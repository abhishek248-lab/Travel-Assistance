from fastapi import HTTPException,APIRouter
from Backend.schema import userRequest
from Backend.login.token import verify_access_token
import os 
from dotenv import load_dotenv
from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated
from langgraph.graph.message import add_messages
from langchain.tools import tool
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import ToolNode,tools_condition
from langchain_tavily import TavilySearch
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver
from Database.database import get_connection





memory = PyMySQLSaver(get_connection())
memory.setup()

router1 = APIRouter()

@router1.post("/homepage/request/{thread_id}")
def home_page(thread_id:str, data:userRequest):
    if not verify_access_token(data.token):
        raise HTTPException(
            status_code=401,
            detail = "could not find the login Details"
        )
    
    @tool
    def search_flight(source: str ,destination:str):

        """
        Search for available flights between two cities on Friday.
        Use ONLY for explicit flight-related requests.
        Required inputs: bhubaneswar and bangaluru.
        Never call for unrelated queries or invent missing details.
        Ask the user for missing information.

        """

        tavily = TavilySearch(max_result=2)
        result = tavily.invoke(f"Available flight from {source} to {destination}")

        return result
    
    llm = init_chat_model(
            model = "gemini-3.5-flash-lite",
            model_provider="google_genai",
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
    
    tools = [search_flight]
    llm_with_tools = llm.bind_tools(tools)

    class AgentState(TypedDict):
        messages: Annotated[list,add_messages]
    
    def agent_node(state: AgentState):
        return {"messages" : [llm_with_tools.invoke(state["messages"])]}
    

    config = {"configurable" : {"thread_id" : data.thread_id}}
    tool_node = ToolNode(tools)


    graph_builder = StateGraph(AgentState)
    
    graph_builder.add_node("agent",agent_node)
    graph_builder.add_node("tools",tool_node)

    graph_builder.add_edge(START,"agent")
    graph_builder.add_conditional_edges("agent",tools_condition)
    graph_builder.add_edge("tools","agent")
    graph_builder.add_edge('agent',END)
    
 
    graph = graph_builder.compile(
        checkpointer=memory
    )
        
    ai_message=graph.invoke(
                {"messages":[HumanMessage(data.user_prompt)]},config=config
            )

    return {"valid_token": True ,"message":ai_message['messages'][-1].content[0]['text']}
