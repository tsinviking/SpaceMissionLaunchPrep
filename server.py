import os
import math
from typing import Literal, Optional, Dict, Any, List, Annotated

from fastmcp import FastMCP
# from mcp.server.fastmcp import FastMCP
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.vectorstores import VectorStore

# Initialize MCP Server
mcp = FastMCP("FalconPrep", stateless_http=True)

# ==============================================================================
# 🧠 CORE CONSTANTS (The Engineering Brain)
# ==============================================================================

ENVELOPES: Dict[str, Dict[str, Any]] = {
    "1U_CubeSat": {"L": 10, "W": 10, "H": 11.35, "max_mass": 2.0},
    "3U_CubeSat": {"L": 10, "W": 10, "H": 34.05, "max_mass": 5.0},
    "15_Inch_ESPA": {"L": 61.0, "W": 71.0, "H": 71.0, "max_mass": 220.0},
}

PRICING_MODEL: Dict[str, int] = {
    "base_rate_per_kg": 6500,
    "min_plate_fee": 300000
}

# ==============================================================================
# 🗄️ RESOURCE: Knowledge Base (VectorStore Connection)
# ==============================================================================

DB_PATH = "./falcon_db"

@mcp.resource("knowledge://rideshare/spacex-manuals-v1")
def get_knowledge_base_resource() -> Any:
    """
    Initializes and returns the query client for the persistent ChromaDB vector store.

    This resource loads the SpaceX Payload User Guides and uses a local 
    HuggingFace embedding model for zero-cost operation. The return type is 
    Any to prevent Pydantic serialization errors during FastMCP startup.

    Returns:
        Any (Chroma VectorStore instance): The connected vector store object.
    """
    print(f"Attempting to load ChromaDB client from {DB_PATH}...")
    try:
        embedding_model = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
        vectorstore = Chroma(
            persist_directory=DB_PATH,
            embedding_function=embedding_model  
        )
        
        print("✅ KnowledgeBaseResource loaded successfully.")
        return vectorstore
    except Exception as e:
        print(f"❌ ERROR: Did you run 'python ingest.py'? Error: {e}")
        return None

# ==============================================================================
# 🗣️ PROMPT TEMPLATE
# ==============================================================================

@mcp.prompt()
def launch_readiness_summary_prompt(
    payload_name: str,
    fit_check_result: str,
    hazard_classification_result: Dict[str, Any],
    cost_estimate: str,
    required_documents_list: str,
    timeline_summary: str,
) -> str:
    """
    Instructs the AI Agent on how to synthesize the structured tool outputs
    into a comprehensive, final launch readiness report for the user.

    Args:
        payload_name (str): The name of the satellite/payload.
        fit_check_result (str): Output from the check_plate_fit tool.
        hazard_classification_result (Dict[str, Any]): Output from the classify_hazard tool.
        cost_estimate (str): Output from the calculate_launch_cost tool.
        required_documents_list (str): Output from the required_documents tool.
        timeline_summary (str): Output from the timeline_check tool.

    Returns:
        str: The full system prompt instructing the LLM on synthesis.
    """
    hazard_level = hazard_classification_result.get('level', 'N/A')
    return f"""
    You are the **FalconPrep Launch Readiness Assistant**, an expert in SpaceX rideshare compliance.
    Your task is to synthesize the following tool outputs for payload **'{payload_name}'**.
    
    **Guidelines**
    1. Lead with Fit + Hazard.
    2. Use bullet points.
    3. Use professional but friendly compliance language.
    
    --- OUTPUTS ---
    Fit Check:
    {fit_check_result}
    
    Hazard: {hazard_level}
    Flags: {hazard_classification_result.get('risk_flags', [])}
    
    Cost Estimate:
    {cost_estimate}
    
    Required Documents:
    {required_documents_list}
    
    Timeline:
    {timeline_summary}
    ---
    
    **Produce a final summary now.**
    """

# ==============================================================================
# 🛠️ TOOLS
# ==============================================================================

@mcp.tool()
def get_launch_requirements(
    knowledge_base: Annotated[Any, mcp.resource("knowledge://rideshare/spacex-manuals-v1")] = None,
    payload_type: str = "",
    orbit: str = "",
) -> str:
    """
    RAG-Based: Retrieves qualitative launch requirements from the ingested SpaceX payload manuals.

    Queries the vector store for detailed technical and integration requirements
    based on the payload type and target orbit.

    Args:
        knowledge_base (Any): The injected Chroma VectorStore client.
        payload_type (str): The type of payload (e.g., 'CubeSat', 'Cake Topper').
        orbit (str): The intended orbit (e.g., 'SSO', 'LEO').

    Returns:
        str: A string containing the relevant context found in the manuals.
    """
    query = f"requirements for {payload_type} in {orbit} orbit mechanical electrical communication"
    try:
        results = knowledge_base.similarity_search(query, k=3)
        context = "\n\n".join([doc.page_content for doc in results])
    except Exception as e:
        context = f"ERROR during knowledge query: {e}"
    return f"""
    📄 RAG REQUIREMENTS (Based on manuals):
    {context}
    """

@mcp.tool()
def check_plate_fit(
    length_cm: float,
    width_cm: float,
    height_cm: float,
    mass_kg: float,
) -> str:
    """
    Logic Tool: Checks if a payload's bounding box and mass fit standard rideshare interfaces.

    Compares the user-provided dimensions and mass against predefined standards
    (1U, 3U, ESPA-class).

    Args:
        length_cm (float): Payload length in centimeters.
        width_cm (float): Payload width in centimeters.
        height_cm (float): Payload height in centimeters.
        mass_kg (float): Payload mass in kilograms.

    Returns:
        str: A string indicating success and compatible interfaces, or a failure detail.
    """
    fits, fails = [], []
    user_dims = sorted([length_cm, width_cm, height_cm])

    for name, specs in ENVELOPES.items():
        env_dims = sorted([specs["L"], specs["W"], specs["H"]])
        mass_ok = mass_kg <= specs["max_mass"]
        geo_ok = all(u <= e for u, e in zip(user_dims, env_dims))

        if mass_ok and geo_ok:
            fits.append(name)
        else:
            reasons = []
            if not mass_ok: reasons.append(f"Overweight (Limit: {specs['max_mass']}kg)")
            if not geo_ok: reasons.append("Geometry Violation")
            fails.append(f"{name}: {' + '.join(reasons)}")

    if fits:
        return f"✅ FIT SUCCESS: Fits {', '.join(fits)} (Recommend {fits[0]})"
    return f"❌ FIT FAILURE: No fit. Issues: {chr(10).join(fails)}"

@mcp.tool()
def classify_hazard(
    propellant_type: str,
    battery_wh: float,
    pressure_psi: float,
) -> Dict[str, Any]:
    """
    Logic Tool: Determines the payload's Hazard Classification (Standard/Hazardous).

    Classification is based on critical thresholds for propulsion, battery capacity
    (>1 kWh or 1000 Wh), and pressure vessels (>150 PSI).

    Args:
        propellant_type (str): Type of propellant used (e.g., Hydrazine, Xenon, None).
        battery_wh (float): Total energy capacity of batteries in Watt-hours.
        pressure_psi (float): Max operating pressure of any vessel in PSI.

    Returns:
        Dict[str, Any]: Classification level, risk flags, and implication.
    """
    classification, flags = "Standard", []

    if propellant_type.lower() not in ["none", "n/a", "green", "water", "xenon"]:
        classification, flags = "Hazardous", [f"High-Risk Propellant: {propellant_type}"]
    if battery_wh > 1000:
        classification, flags = "Hazardous", flags + [f"Battery > 1kWh ({battery_wh}Wh)"]
    if pressure_psi > 150:
        classification, flags = "Hazardous", flags + [f"Pressure > 150 PSI"]

    if not flags:
        flags.append("Payload appears standard/benign.")

    return {
        "level": classification,
        "risk_flags": flags,
        "implication": (
            "Full multi-phase Safety Review Required"
            if classification == "Hazardous"
            else "Standard single-phase review"
        ),
    }

@mcp.tool()
def calculate_launch_cost(mass_kg: float) -> str:
    """
    Logic Tool: Calculates the estimated launch cost using a linear cost model.

    Applies the base rate per kg, but enforces a minimum plate fee defined in
    the CORE CONSTANTS.

    Args:
        mass_kg (float): Payload mass in kilograms.

    Returns:
        str: A formatted string detailing the mass cost, minimum fee, and total estimate.
    """
    mass_cost = mass_kg * PRICING_MODEL["base_rate_per_kg"]
    final_cost = max(mass_cost, PRICING_MODEL["min_plate_fee"])
    return f"""
    💰 ESTIMATED COST
    Mass Charge: ${mass_cost:,.0f}
    Minimum Plate Fee: ${PRICING_MODEL['min_plate_fee']:,}
    **TOTAL ESTIMATE: ${final_cost:,.0f} USD**
    """

@mcp.tool()
def required_documents(
    knowledge_base: Annotated[Any, mcp.resource("knowledge://rideshare/spacex-manuals-v1")] = None,
    payload_type: str = "",
    hazard_level: Literal["Standard", "Hazardous"] = "Standard",
) -> str:
    """
    RAG & Logic Hybrid: Generates a document checklist, dynamically adding
    specific safety documents if the payload is classified as Hazardous.

    Args:
        knowledge_base (Any): The injected Chroma VectorStore client.
        payload_type (str): The payload type for RAG querying.
        hazard_level (Literal["Standard", "Hazardous"]): The classification from classify_hazard.

    Returns:
        str: The combined list of standard and hazard-specific documentation.
    """
    query = f"required documents for {payload_type} deliverables ICD"
    try:
        results = knowledge_base.similarity_search(query, k=3)
        base_docs = "\n\n".join([doc.page_content for doc in results])
    except Exception as e:
        base_docs = f"ERROR during knowledge query: {e}"

    extra = ""
    if hazard_level == "Hazardous":
        extra = """
        ⚠️ EXTRA HAZARDOUS DOCUMENTS:
        * MSDS for all fluids
        * Burst Test Certificate
        * Propellant Handling Plan
        * Full Safety Review Package (SRDP)
        """

    return f"""
    📑 REQUIRED DOCUMENTS ({payload_type}, {hazard_level})
    {extra}
    ---
    STANDARD (from manual):
    {base_docs}
    """

@mcp.tool()
def timeline_check(
    knowledge_base: Annotated[Any, mcp.resource("knowledge://rideshare/spacex-manuals-v1")] = None,
    hazard_level: Literal["Standard", "Hazardous"] = "Standard",
) -> str:
    """
    RAG & Logic Hybrid: Generates a timeline summary, enforcing stricter safety
    review deadlines for Hazardous payloads based on internal logic.

    Args:
        knowledge_base (Any): The injected Chroma VectorStore client.
        hazard_level (Literal["Standard", "Hazardous"]): The classification from classify_hazard.

    Returns:
        str: The summary including safety milestones and standard integration dates.
    """
    query = "launch campaign schedule L-minus integration deadlines"
    try:
        results = knowledge_base.similarity_search(query, k=3)
        base_timeline = "\n\n".join([doc.page_content for doc in results])
    except Exception as e:
        base_timeline = f"ERROR during knowledge query: {e}"

    if hazard_level == "Hazardous":
        safety = """
        🛑 HAZARDOUS EARLY REVIEWS:
        * L-12m: Phase 0
        * L-9m: Phase 1
        * L-6m: Phase 2
        * L-3m: Phase 3
        """
    else:
        safety = "✅ Standard Review ~L-4 Months"

    return f"""
    🕒 TIMELINE ({hazard_level})
    {safety}
    ---
    STANDARD MILESTONES:
    {base_timeline}
    """

if __name__ == "__main__":
    mcp.run()