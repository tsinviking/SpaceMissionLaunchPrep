import os
from fastmcp import FastMCP
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware


from server import mcp

# app = mcp.app

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# -----------------------------
# Landing Page (Optional UI)
# -----------------------------
@mcp.custom_route("/", methods=["GET"])
async def index(_):
    return HTMLResponse("""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>FalconPrep MCP Server</title>
<style>
    :root {
        --accent: #22d3ee;
        --bg: #020b14;
        --panel: rgba(0,0,0,0.45);
        --border: #1e293b;
        --font: "Roboto Mono", monospace;
        --text-dim: #9ac7e0;
    }
    body {
        margin: 0;
        background: var(--bg);
        font-family: var(--font);
        color: white;
        overflow-x: hidden;
        overflow-y: auto;
        min-height: 100vh;
        position: relative;
    }
    #starfield {
        position: fixed;
        inset: 0;
        width: 100vw;
        height: 100vh;
        z-index: -1;
        display: block;
    }
    .container {
        width: 85vw;
        max-width: 900px;
        margin: 0 auto;
        padding-top: 10vh;
        padding-bottom: 10vh;
        display: flex;
        flex-direction: column;
        gap: 2.5vh;
    }
    h1 {
        font-size: 3.2rem;
        text-transform: uppercase;
        letter-spacing: 0.18rem;
        margin: 0 0 0.5rem 0;
        color: var(--accent);
        font-weight: 900;
        text-align: center;
    }
    .subtitle {
        opacity: 0.75;
        letter-spacing: 0.12rem;
        text-align: center;
        margin-bottom: 2vh;
    }
    .panel {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1.4rem;
        box-shadow: 0px 0px 15px rgba(34,211,238,0.08);
        backdrop-filter: blur(4px);
    }
    .panel h2 {
        margin-top: 0;
        margin-bottom: 0.8rem;
        font-size: 1.25rem;
        color: var(--accent);
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12rem;
    }
    p {
        font-size: 1rem;
        line-height: 1.55;
        color: var(--text-dim);
    }
    ul {
        padding-left: 1.2rem;
        margin: 0;
    }
    li {
        color: var(--text-dim);
        margin-bottom: 0.5rem;
        font-size: 1rem;
    }
    code {
        color: var(--accent);
    }
</style>
</head>

<body>
<canvas id="starfield"></canvas>

<div class="container">

    <h1>FalconPrep</h1>
    <p class="subtitle">AI Launch Integration Assistant</p>

    <div class="panel"><h2>Problem</h2>
        <p>Launch teams must navigate 200–400+ pages of SpaceX rideshare manuals, unclear pricing, and slow email back-and-forth.</p>
    </div>

    <div class="panel"><h2>Pain Points</h2>
        <ul>
            <li>Complex requirements & engineering jargon</li>
            <li>Slow cost estimation</li>
            <li>Unclear safety & propellant rules</li>
            <li>Scattered planning tools (PDFs, Excel, emails)</li>
        </ul>
    </div>

    <div class="panel"><h2>Solution</h2>
        <p>FalconPrep turns the documentation into structured MCP tools so AI agents can compute requirements, costs, hazards, timelines, and orbital dynamics.</p>
    </div>

    <div class="panel"><h2>Core Tools</h2>
        <ul>
            <li>check_plate_fit</li>
            <li>classify_hazard</li>
            <li>calculate_launch_cost</li>
            <li>get_launch_requirements</li>
            <li>required_documents</li>
            <li>timeline_check</li>
            <li>fetch_gp_data_tool</li>
            <li>propagate_orbit_tool</li>
            <li>collision_check_tool</li>
        </ul>
    </div>

    <div class="panel"><h2>How to Use</h2>
        <ul>
            <li>Connect with an MCP client</li>
            <li>SSE endpoint: <code>/sse</code></li>
            <li>Supports all tool calls via JSON</li>
        </ul>
    </div>

</div>

<script>
/* starfield js animation preserved */
const canvas = document.getElementById("starfield");
const ctx = canvas.getContext("2d");
let stars = [];

function resizeCanvas() {
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;
}
function initStars() {
    resizeCanvas();
    stars = Array.from({ length: 450 }, () => ({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        speed: Math.random() * 0.7 + 0.2
    }));
}
let lastScrollY = 0;
let scrollSpeed = 0;
window.addEventListener("scroll", () => {
    const current = window.scrollY;
    scrollSpeed = current - lastScrollY;
    lastScrollY = current;
});
let smoothScroll = 0;
function animateStars() {
    smoothScroll += (scrollSpeed - smoothScroll) * 0.05;

    ctx.fillStyle = "#020b14";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = "white";

    for (const s of stars) {
        ctx.fillRect(s.x, s.y, 1.5, 1.5);

        const scrollBoost = smoothScroll * 0.05;

        s.y += s.speed + scrollBoost;

        if (s.y > canvas.height) s.y -= canvas.height;
        if (s.y < 0) s.y += canvas.height;
    }

    requestAnimationFrame(animateStars);
}
window.addEventListener("resize", resizeCanvas);
initStars();
animateStars();
</script>

</body>
</html>
""")


# -----------------------------
# Run FastMCP (with SSE)
# -----------------------------
HF_SPACE_PORT = int(os.getenv("PORT", 7860))
HF_SPACE_HOST = os.getenv("HOST", "0.0.0.0")



if __name__ == "__main__":
    print("🚀 FalconPrep MCP Server starting...")
    if hasattr(mcp, '_app'):
        mcp._app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    mcp.run(
        transport="sse",
        host=HF_SPACE_HOST,
        port=HF_SPACE_PORT,
    )
