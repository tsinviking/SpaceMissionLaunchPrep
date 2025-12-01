# 🛰️ FalconPrep – AI Launch Integration Assistant

Welcome to our submission for the **Hugging Face GenAI Agents & MCP Hackathon**!  

This project showcases a multi-agent system powered by **FastMCP** and **LangChain**, designed to streamline SpaceX rideshare payload integration. FalconPrep helps launch teams compute payload fit, hazard classification, cost estimates, required documents, timelines, and orbital dynamics using AI-driven tools.

**Track Tag:** `building-mcp-track-enterprise`  
**Demo Video (1-5 min):** https://drive.google.com/file/d/1nqpjxzkY0GSUSfmrw5OUKu8x5thMvaa_/view

---

## 🌐 Project Overview

FalconPrep leverages autonomous tools and agents that collaborate to perform complex launch readiness workflows:

- **🛰️ Fit Check Tool (`check_plate_fit`)**: Verifies payload dimensions and mass against standard rideshare interfaces.  
- **⚠️ Hazard Classification Tool (`classify_hazard`)**: Assesses propellants, battery capacity, and pressure vessels.  
- **💰 Launch Cost Tool (`calculate_launch_cost`)**: Computes estimated launch cost with base rates and minimum plate fees.  
- **📄 Document Checklist Tool (`required_documents`)**: Generates mandatory documentation list for standard and hazardous payloads.  
- **🕒 Timeline Tool (`timeline_check`)**: Summarizes key integration and safety review milestones.  
- **🚀 Orbital Tools**:  
  - `fetch_gp_data_tool` – Retrieves real-time TLE and orbital state vectors.  
  - `propagate_orbit_tool` – Computes future orbital positions and velocity propagation.  
  - `collision_check_tool` – Checks for potential conjunctions and collisions with other objects in orbit.  

These tools integrate with a **RAG-enabled knowledge base**, powered by **Chroma VectorStore** and **HuggingFace embeddings**, which contains SpaceX rideshare manuals, payload integration guidelines, and operational procedures.

---

## 🗂️ Data Sources & Knowledge Base

- **SpaceX Payload User Guides** – Mechanical, electrical, and communication requirements.  
- **RAG Retrieval** – AI tools query manuals via vector search to provide actionable guidance.  
- **Orbital Data** – Real-time TLE (Two-Line Elements) sourced from public tracking APIs for orbit propagation and collision checks.

---

## 🧩 Core Components

### 👁️ Agents & Tools

- **Fit & Hazard Tools**:  
  Handle structural fit checks, propellant and battery risk classification, and mass-based cost evaluation.  

- **Document & Timeline Tools**:  
  Generate required paperwork and check timelines based on payload hazard levels.  

- **Orbital Tools**:  
  Fetch orbital data, propagate orbits, and detect potential collisions in LEO, SSO, and higher orbits.

### 🔧 Technical Stack

- **MCP Server**: FastMCP (stateless HTTP, SSE endpoint)  
- **VectorStore & Embeddings**: Chroma + HuggingFace `all-MiniLM-L6-v2`  
- **Python Tools**: Fully modular and type-annotated, ready for production  

### 🎨 User Interface (Dashboard)

- Landing page shows problem, solution, core tools, and usage instructions.  
- SSE endpoint allows full JSON-based tool calls for any MCP client.  

---

## 📦 How it Works

1. **Payload Input**  
   - User provides payload dimensions, mass, orbit, and hazard parameters.

2. **Tool Execution**  
   MCP invokes tools in sequence:  
   - **`check_plate_fit`** → Verifies payload fits standard rideshare interfaces.  
   - **`classify_hazard`** → Evaluates propellant, battery, and pressure vessel risks.  
   - **`calculate_launch_cost`** → Computes estimated launch cost based on mass.  
   - **`required_documents`** → Generates required paperwork for standard or hazardous payloads.  
   - **`timeline_check`** → Summarizes key integration and safety review milestones.  
   - **Orbital Tools**:  
     - **`fetch_gp_data_tool`** → Retrieves real-time TLEs and orbital state vectors.  
     - **`propagate_orbit_tool`** → Computes future positions and velocities of the payload.  
     - **`collision_check_tool`** → Detects potential conjunctions and collisions with other space objects.

3. **RAG Queries**  
   - Each tool queries the vector store for relevant manuals or documentation context.

4. **Synthesis**  
   - The `launch_readiness_summary_prompt` merges all tool outputs into a coherent launch readiness report.

5. **Output**  
   - Full report delivered, including:  
     - Fit validation  
     - Hazard level and flags  
     - Cost estimate  
     - Required documents  
     - Timeline  
     - Orbital trajectory and collision assessment

---

## 📽️ Demo Video

Watch FalconPrep in action: 
 

---

## 🏁 How to Use

1. Make sure nvm is version 20+
2. Configure Claude Desktop by adding this to claude_desktop_config.json file:
{
  "mcpServers": {
    "fleetmind": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://mcp-1st-birthday-falconprep.hf.space/sse"
      ]
    }
  }
}
