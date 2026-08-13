import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.agents import AgentExecutor, tool, create_tool_calling_agent
import ast
import re
from error import handle_errors


# Helper function to extract values from array string
@handle_errors
def extract_values(array_string):
    # Convert the array string to a list
    array_string = array_string.replace("array(", "").replace(", dtype=object)", "")
    return ast.literal_eval(array_string)


# Function to format key names into a readable string
@handle_errors
def format_key(key):
    key = key.replace("_", " ").lower()
    key = " ".join(word.capitalize() for word in key.split())
    if not key.endswith("s"):
        key += "s"
    return key


# Function to generate sentences based on the key and its values
@handle_errors
def generate_sentence(key, values):
    filtered_values = [v for v in values if v is not None]
    formatted_key = format_key(key)

    return f"{formatted_key} are {', '.join(map(str, filtered_values))}"


@handle_errors
@st.cache_resource
def getDB2(llm_param):

    # Generate sentences for all keys
    sentences = []
    for key, array_string in llm_param.items():
        # values = extract_values(array_string)
        values = array_string
        sentence = generate_sentence(key, values)
        sentences.append(sentence)

    #    texts = ["countries are japan,australia,italy, france", "cost center level 2 are r&d, corporate, revenue", "slt are chris, maggie, raj"]
    db = FAISS.from_texts(
        sentences,
        OpenAIEmbeddings(
            chunk_size=500,
            default_headers={"x-indeed-redact-allow": "*"},
            model="text-embedding-3-small",
        ),
    )
    return db


@tool
@handle_errors
def pick_countries(countries: list) -> str:
    """Select countries to the filter."""
    st.session_state.selected_countries = countries
    return {"countries": countries}


@tool
@handle_errors
def pick_slts(slts: list) -> str:
    """Select SLTs to the filter."""
    st.session_state.selected_slt = slts
    return {"slts": slts}


@tool
@handle_errors
def pick_regions(regions: list) -> str:
    """Select regions to the filter."""
    st.session_state.selected_regions = regions
    return {"regions": regions}


@tool
@handle_errors
def pick_cchl2s(cchl2s: list) -> str:
    """Select CCHL2 to the filter."""
    st.session_state.selected_cchl2 = cchl2s
    return {"cchl2s": cchl2s}


@tool
@handle_errors
def pick_cchl3s(cchl3s: list) -> str:
    """Select CCHL3 to the filter."""
    st.session_state.selected_cchl3 = cchl3s
    return {"cchl3s": cchl3s}


@tool
@handle_errors
def pick_cchl4s(cchl4s: list) -> str:
    """Select CCHL4 to the filter."""
    st.session_state.selected_cchl4 = cchl4s
    return {"cchl4s": cchl4s}


@tool
@handle_errors
def pick_slt_1s(slt_1s: list) -> str:
    """Select SLT +1 to the filter."""
    st.session_state.selected_slt_1 = slt_1s
    return {"slt_1s": slt_1s}


@tool
@handle_errors
def pick_job_levels(job_levels: list) -> str:
    """Select job levels to the filter."""
    st.session_state.selected_job_lev = job_levels
    return {"job_levels": job_levels}


# New Filter Is manager
@tool
@handle_errors
def pick_is_manager(is_manager: list) -> str:
    """Select is manager to the filter."""
    st.session_state.selected_is_mgr = is_manager
    return {"is_manager": is_manager}

# New Filter job family
@tool
@handle_errors
def pick_job_family(job_family: list) -> str:
    """Select job family to the filter."""
    st.session_state.selected_job_fam = job_family
    return {"job_family": job_family}


@tool
@handle_errors
def pick_view_dimension(dimension: str) -> dict:
    """
    Select the dimension to view the data.
    """
    if dimension.lower() in [d.lower() for d in st.session_state.VIEW_BY_CHOICES]:
        st.session_state.selected_view_by_choice = [
            d.lower() for d in st.session_state.VIEW_BY_CHOICES
        ].index(dimension.lower())

    return {"view_dimension": dimension}


@handle_errors
def llm_experimental(llm_param, query):

    st.session_state.selected_regions = ["All"]
    st.session_state.selected_countries = ["All"]
    st.session_state.selected_cchl2 = ["All"]
    st.session_state.selected_cchl3 = ["All"]
    st.session_state.selected_cchl4 = ["All"]
    st.session_state.selected_slt = ["All"]
    st.session_state.selected_slt_1 = ["All"]
    st.session_state.selected_job_lev = ["All"]
    st.session_state.selected_job_fam = ["All"]
    st.session_state.selected_is_mgr = ["All"]
    st.session_state.selected_view_by_choice = (
        0  # 0 being the first element of view_by_choices
    )

    if query == "":
        return

    relevant_contexts = getDB2(llm_param).similarity_search_with_score(query, 5)

    contexts = ""
    for relevant_context in relevant_contexts:
        contexts += relevant_context[0].page_content

    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0,
        default_headers={"x-indeed-redact-allow": "*"},
    )
    # tools = [pick_countries, pick_slts, pick_regions, pick_cchl2s, pick_cchl3s, pick_cchl4s, pick_slt_1s, pick_job_levels, pick_view_dimension]
    tools = [
        pick_countries,
        pick_slts,
        pick_regions,
        pick_cchl2s,
        pick_cchl3s,
        pick_slt_1s,
        pick_is_manager,
        pick_job_family,
        pick_view_dimension,
    ]
    model_openai = model.bind_tools(tools)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                f"Answer the following question based only on the provided context. Each tool should be called only once. pick_view_dimension is a priority tool over others.<context>{contexts}<context>",
            ),
            ("user", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(model_openai, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    result = agent_executor.invoke({"input": query}, return_only_outputs=True)

    return result
