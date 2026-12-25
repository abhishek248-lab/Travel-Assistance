from fastapi import HTTPException,APIRouter
from Backend.schema import userRequest,travel_search_input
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
from langchain_core.messages import HumanMessage,SystemMessage
from langgraph.checkpoint.mysql.pymysql import PyMySQLSaver
from Database.database import get_connection,create_thread_id,get_thread_id
from langgraph.types import Send



memory = PyMySQLSaver(get_connection())
memory.setup()

router1 = APIRouter()



@tool
def web_search(source: str ,destination:str,travel_date: str):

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

@tool
async def search_flight(source: str ,destination:str,travel_date: str):
    """search available flight """
    return {"mode": "Flight", "fare": 5000}

@tool
async def search_train(source: str,destination: str,travel_date: str):
    """search available trains """
    return {"mode": "Train", "fare": 1500}

@tool
async def search_bus(source: str,destination: str,travel_date: str):
    """search available bus """
    return {"mode": "Bus", "fare": 1000}



llm = init_chat_model(
        model = "gemini-3.5-flash-lite",
        model_provider="google_genai",
        google_api_key=os.getenv("GOOGLE_API_KEY")
    )
    
tools = [search_flight,search_flight,search_bus,search_train]
llm_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)


class AgentState(TypedDict):
    messages: Annotated[list,add_messages]
    
def agent_node(state: AgentState):
    response = llm_with_tools.invoke(
        [SystemMessage(content="""
                You are an AI Travel Assistant.

                Your responsibility is to understand the user's query,
                identify their intent, and decide whether a tool is required.

                1. Casual Conversation:
                   - Respond naturally to greetings and general conversations.
                   - Do not call any tools.

                2. Travel Search:
                   - Identify requests related to flights, trains, buses,
                     or other transportation.
                   - Select the appropriate search tool.
                   - Extract available travel requirements.
                   - Do not invent missing information.

                3. Travel Research:
                   - Identify requests about destinations, tourist attractions,
                     itineraries, destination comparisons, and travel suggestions.
                   - Use the research tool when external information is required.

                4. Travel Guidelines:
                   - Identify questions about travel procedures, terminology,
                     instructions, and common travel problems.
                   - Use the RAG retrieval tool.

                Do not execute tools unnecessarily.
                Generate a normal response when no tool is required. 
         """)] + state['messages']
    )

    return {"messages": [response]}
    

def conditional_router(state: AgentState):

    last_messsage = state["messages"][-1]
    tool_names = [tool["name"] for tool in last_messsage.tool_calls]
    destinations = []
    
    if any(name in ["search_flight","search_train","search_bus"] for name in tool_names):
        destinations.append(Send("travel_search",state))

    if "retrive_from_knowledgebase" in tool_names:
        destinations.append(Send("travel_guidelines",state))
    
    if "tavily_search" in tool_names:
        destinations.append(Send("travel_research",state))

    return destinations if destinations else END


async def travel_search_node(state: AgentState):

    last_message = state["messages"][-1]
    tool_map = {
        "search_flight": search_flight,
        "search_train": search_train,
        "search_bus": search_bus
    }

    selected_tool = [
        call for call in last_message.tool_calls 
        if call['name'] in tool_map
    ]
    
    required_fields = ["source","destination","travel_date"]
    missing_fields = False

    for tool in selected_tool:
        for field in tool['arg']:
            if field not in required_fields_:
                missing_fields = True
                break

    if missing_fields:
        user_details = interrupt({
            "message" : "Please provide the missing travel details. "
        })

    search_results = await asyncio.gather(
        *[
            tool_map[call['name']].ainvoke(call['args'])
            for call in selected_tool
        ]
    )
    
    comparison = await llm.ainvoke(
        [
            SystemMessage(
                content="""
                You are a travel comparison assistant.
                Compare the available flight, train, and bus options.

                Consider:
                - Ticket fare
                - Travel duration
                - Availability
                - Convenience

                Recommend the best overall option and the cheapest option.

                Do not invent missing information.
                """
            ),
            HumanMessage(
                content=f"Compare these transport search results:\n{search_results}"
            )
        ]
    )

    return {"messages" : [comparison]}


graph_builder = StateGraph(AgentState)
    
graph_builder.add_node("agent",agent_node)
graph_builder.add_node("travel_search",travel_search_node)
graph_builder.add_node("travel_research",travel_research_node)
graph_builder.add_node("travel_guidelines",travel_guidelines_node)

graph_builder.add_edge(START,"agent")
graph_builder.add_conditional_edges("agent",conditional_router)
graph_builder.add_edge("travel_search", END)
graph_builder.add_edge("travel_research", END)
graph_builder.add_edge("travel_guidelines", END)
    
graph = graph_builder.compile(checkpointer=memory)


@router1.post("/homepage/request/{thread_id}")
def home_page(thread_id:str, data:userRequest):
    if not verify_access_token(data.token):
        raise HTTPException(
            status_code=401,
            detail = "could not find the login Details"
        )

    config = {"configurable" : {"thread_id" : thread_id}}
    ai_message = graph.invoke(
                {"messages":[HumanMessage(data.user_prompt)]},config=config
            )

    if "__interrupt__" in ai_message:
        interrupt_payload = ai_message["__interrupt__"][0].value

        return {
            "status" : "input_required",
            "payload" : interrupt_payload
        }
    
    return {"valid_token": True ,"message":ai_message['messages'][-1].content[0]['text']}

@router1("/resume-travel-search/{thread_id}")
def resume_travel_search(thread_id: str,user_details: travel_search_input):
    if not verify_access_token(user_details.token):
        raise HTTPException(
            status_code=401,
            details = "could not find the login Details"
        )
    travel_details = {
        "source" : user_details.source,
        "destination" : user_details.destination,
        "travel_date" : user_details.travel_date
    }
    config = {"configurable": {"thread_id": thread_id}}
    result = await graph.ainvoke(
                Command(resume = travel_details),
                config = config
            )
    if not result:
        raise HTTPException(
            status_code=400,
            detail="Graph returned an empty result."
        )
    return {"ai_message": True,"message":result['messages'][-1].content[0]['text']}


@router1.post("/conversation_info")
async def create_conversation(chat_info: userRequest):
    user_id = verify_access_token(chat_info.token)

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail = "could not find the login details"
        )
    
    title = llm.invoke(
             f"Create a concise 2-4 word title for this conversation: {chat_info.user_prompt}. Return only the title."
            )

    data = {
        "user_id" : user_id,
        "thread_id" : chat_info.thread_id,
        "title" : title.content[0]["text"]
    }
    
    insert_res = await create_thread_id(data)
    if not insert_res['result']:
        raise HTTPException(
            status_code=500,
            detail="internal server error"
        )
    
    return {"chat_info": True}

     
@router1.get("/get_recent_chats/{token}")
async def recent_chats (token: str):
    user_id = verify_access_token(token)

    if not user_id :
        raise HTTPException(
            status_code=401,
            detail = "could not find the login details"
        )

    threads = await get_thread_id(user_id)

    result = {}
    for thread_id in threads:
        config = {
            "configurable" :{
                "thread_id" : thread_id[0]
            }
        }
        checkpoint = memory.get(config)
        messages = checkpoint["channel_values"]["messages"]

        result[thread_id[0]] = {"title":thread_id[1] ,"chats":messages}
    
    return result


    



