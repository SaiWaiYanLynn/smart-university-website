"""The supervisor graph, built with LangGraph and LangChain.

One graph decides what happens with a message:  supervisor  ->  validator  ->  decision.
  supervisor  A model on OpenRouter reads the chat and the tools that the role of the user may use. It calls one tool or it answers.
  validator   Plain code. It removes argument names that the tool does not have, and values like "none". It never lets the model add a tool.
  decision    A ToolCall or a Reply. The engine runs the tool. The engine, and not the model, decides that a write needs a yes.

The model sees only the tools of the role of the user (the role filter). One graph run uses one model call.
"""
import re
from typing import TypedDict

import httpx
import openai
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from .config import settings


class Unavailable(Exception):
    """The model cannot answer now: a limit, a timeout or an error."""


class Decision(TypedDict, total=False):
    tool: str | None
    args: dict
    text: str


class State(TypedDict, total=False):
    messages: list[BaseMessage]
    tools: list[dict]  # the tools of the role, in the OpenAI format
    schemas: dict  # tool name -> the property names that it has
    answer: AIMessage
    decision: Decision


def clean_args(args: object, allowed: set[str]) -> dict:
    """Keeps only the arguments that the tool has, and drops empty words that small models write for a missing value."""
    if not isinstance(args, dict):
        return {}
    return {k: v for k, v in args.items() if k in allowed and not (isinstance(v, str) and v.strip().lower() in ('none', 'null', ''))}


def plain(text: str) -> str:
    """The chat shows plain text, so markdown marks are removed."""
    return re.sub(r'[*_`#]+', '', text or '').strip()


def build(model: ChatOpenAI):
    async def supervisor(state: State) -> State:
        runner = model.bind_tools(state['tools'], tool_choice='auto')
        return {'answer': await runner.ainvoke(state['messages'])}

    def route(state: State) -> str:
        return 'validator' if state['answer'].tool_calls else 'reply'

    def validator(state: State) -> State:
        call = state['answer'].tool_calls[0]  # one step for each turn: the first call counts
        known = state['schemas'].get(call['name'])
        # A tool that the role does not have goes on as it is. The engine refuses it and writes an audit record.
        return {'decision': {'tool': call['name'], 'args': clean_args(call.get('args'), known if known is not None else set(call.get('args') or {}))}}

    def reply(state: State) -> State:
        content = state['answer'].content
        text = plain(content if isinstance(content, str) else ' '.join(p.get('text', '') for p in content if isinstance(p, dict)))
        if not text:
            raise Unavailable('The model sent an empty answer.')
        return {'decision': {'tool': None, 'args': {}, 'text': text}}

    graph = StateGraph(State)
    graph.add_node('supervisor', supervisor)
    graph.add_node('validator', validator)
    graph.add_node('reply', reply)
    graph.add_edge(START, 'supervisor')
    graph.add_conditional_edges('supervisor', route, {'validator': 'validator', 'reply': 'reply'})
    graph.add_edge('validator', END)
    graph.add_edge('reply', END)
    return graph.compile()


def chat_model(transport: httpx.AsyncBaseTransport | None = None) -> ChatOpenAI:
    return ChatOpenAI(
        model=settings.openrouter_model, api_key=settings.openrouter_api_key, base_url='https://openrouter.ai/api/v1',
        temperature=0.2, max_tokens=400, timeout=40, max_retries=0,  # no hidden retry: a retry would spend one more call of the free quota
        default_headers={'HTTP-Referer': 'https://localhost', 'X-Title': 'Thales University prototype'},
        http_async_client=httpx.AsyncClient(transport=transport, timeout=40) if transport else None)


def to_messages(raw: list[dict]) -> list[BaseMessage]:
    kinds = {'system': SystemMessage, 'user': HumanMessage, 'assistant': AIMessage}
    return [kinds[m['role']](content=m['content']) for m in raw]


async def run(raw_messages: list[dict], tools: list[dict], transport: httpx.AsyncBaseTransport | None = None) -> Decision:
    """Runs the graph once. Every failure of the model service becomes Unavailable, so the engine can use the scripted brain."""
    state: State = {'messages': to_messages(raw_messages), 'tools': tools, 'schemas': {t['function']['name']: set(t['function']['parameters'].get('properties', {})) for t in tools}}
    try:
        result = await build(chat_model(transport)).ainvoke(state)
    except openai.RateLimitError as e:
        raise Unavailable('The free model limit is reached.') from e
    except openai.APITimeoutError as e:
        raise Unavailable('The model did not answer in time.') from e
    except openai.APIConnectionError as e:
        raise Unavailable('The model could not be reached.') from e
    except openai.APIStatusError as e:
        raise Unavailable(f'The model service answered {e.status_code}.') from e
    except (KeyError, IndexError, TypeError, ValueError) as e:
        raise Unavailable('The model answer had an unexpected shape.') from e
    return result['decision']
