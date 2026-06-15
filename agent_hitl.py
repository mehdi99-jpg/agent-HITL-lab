from langchain.tools import tool, ToolRuntime
from langchain.agents import create_agent, AgentState
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_ollama import ChatOllama
from langchain.messages import HumanMessage
from langgraph.types import Command

# PARTIE 1 : Définition des outils

@tool
def read_email(runtime: ToolRuntime) -> str:
    """Read an email from the given address."""
    # take email from state
    return runtime.state["email"]

@tool
def send_email(body: str) -> str:
    """Send an email to the given address with the given subject and body."""
    # fake email sending
    print(f"DEBUG: Executing send_email with body: {body}")
    return f"Email sent"

# PARTIE 2 : Création d’un agent HITL

class EmailState(AgentState):
    email: str

agent = create_agent(
    model="ollama:llama3.2:3b", 
    tools=[read_email, send_email],
    state_schema=EmailState,
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "read_email": False,
                "send_email": True,
            },
            description_prefix="Tool execution requires approval",
        ),
    ],
)

# Tester l’agent
print("\n--- TEST INITIAL & INTERRUPT ---")
config = {"configurable": {"thread_id": "1"}}
response = agent.invoke(
    {
        "messages": [HumanMessage(content="Veuillez lire mon e-mail et envoyer une réponse immédiatement. Envoyez la réponse maintenant dans le même fil de discussion.")],
        "email": "Bonjour Sara, je vais être en retard pour notre réunion de demain. Pouvons-nous la reprogrammer ? Cordialement, Sofia"
    },
    config=config
)

# Afficher le message interrompu avec metadata
if '__interrupt__' in response:
    print("Interrupt occurred as expected.")
    # print(response['__interrupt__'])
    print("Interrupted Tool Args:", response['__interrupt__'][0].value['action_requests'][0]['args']['body'])
else:
    print("No interrupt occurred.")

import json

# Helper to clean and display messages
def print_clean_message(label, message):
    content = message.content
    
    # Try to parse content if it's a JSON string
    try:
        # Some models output "assistant\n{...}" or similar, let's try to find the JSON part
        json_start = content.find('{')
        if json_start != -1:
            json_str = content[json_start:]
            data = json.loads(json_str)
            if 'name' in data:
                content = f"Action: {data['name']}"
                if 'parameters' in data:
                    # Try to find a 'body' or 'message' to show
                    params = data['parameters']
                    if 'body' in params:
                        content += f" (Content: {params['body']})"
                    elif 'message' in params:
                        content += f" (Message: {params['message']})"
                elif 'args' in data:
                    content += f" (Args: {data['args']})"
    except:
        pass

    # If the content is empty but there are tool calls in the object itself
    if not content and hasattr(message, 'tool_calls') and message.tool_calls:
        call = message.tool_calls[0]
        content = f"Action: {call['name']} (Args: {call['args']})"
    
    print(f"{label} {content}")

# PARTIE 3 : Approuver le résultat
print("\n--- PARTIE 3 : Approving ---")
response = agent.invoke(
    Command(
        resume={"decisions": [{"type": "approve"}]}
    ),
    config=config 
)
print_clean_message("Final Message:", response['messages'][-1])


# PARTIE 4 : Refuser le résultat
print("\n--- PARTIE 4 : Rejecting ---")
config_reject = {"configurable": {"thread_id": "2"}}
agent.invoke(
    {
        "messages": [HumanMessage(content="Veuillez lire mon e-mail et envoyer une réponse immédiatement.")],
        "email": "Bonjour Sara, je serai en retard pour notre réunion."
    },
    config=config_reject
)

response = agent.invoke(
    Command(  
        resume={
            "decisions": [
                {
                    "type": "reject",
                    "message": " J’annule notre rendez-vous."
                }
            ]
        }
    ),  
    config=config_reject 
)  
print("Final Message after rejection:", response['messages'][-1].content)

# PARTIE 5 : Modifier le résultat
print("\n--- PARTIE 5 : Modifying ---")
config_edit = {"configurable": {"thread_id": "3"}}
agent.invoke(
    {
        "messages": [HumanMessage(content="Veuillez lire mon e-mail et envoyer une réponse immédiatement.")],
        "email": "Bonjour Sara, je serai en retard pour notre réunion."
    },
    config=config_edit
)

response = agent.invoke(
    Command(  
        resume={
            "decisions": [
                {
                    "type": "edit",
                    "edited_action": {
                        "name": "send_email",
                        "args": {"body": "Je suis désolée mais je dois annuler notre rendez-vous je ne serais pas libre. Sara"},
                    }
                }
            ]
        }
    ),  
    config=config_edit
)  
print_clean_message("Final Message after modification:", response['messages'][-1])

