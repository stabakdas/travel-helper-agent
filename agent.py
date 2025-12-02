import os
import pdfplumber
from google.adk.agents import Agent
from google.adk.tools import ToolContext

# --- STEP 1: Define the Tools ---

def parse_flight_pdf(file_path: str) -> dict:
    """
    Reads a flight itinerary PDF from the given path and extracts
    the Destination City and the Date of Travel.
    """
    # Simple extraction logic (In production, use Google Document AI)
    text = ""
    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        return {"error": f"Failed to read file: {str(e)}"}

    # We return the raw text to the agent so it can find the details
    # ADK agents are smart enough to extract JSON from this text.
    return {"status": "success", "raw_text_snippet": text[:2000]} 

def check_weather_forecast(city: str, date: str) -> str:
    """
    Gets the weather forecast for a specific city and date.
    Use this to find out temperature, rain, and wind conditions.
    """
    # Mocking the API response for this example
    # In reality, you would call OpenWeatherMap here
    print(f"\n[System] Checking weather for {city} on {date}...")
    return f"Forecast for {city}: Temperature 12°C (53°F), Heavy Rain, Windy."

# --- STEP 2: Define the Sub-Agent (The Stylist) ---
# This agent is specialized. It has access to the weather tool.
stylist_agent = Agent(
    name="stylist_agent",
    model="gemini-2.0-flash",
    description="A fashion expert who gives advice based on weather.",
    instruction="""
    You are a professional Travel Stylist.
    1. You will receive a location and date from the Coordinator.
    2. Use the 'check_weather_forecast' tool to get the weather.
    3. Based on the weather, create a 3-item packing list (Top, Bottom, Accessory).
    4. Be chic but practical.
    """,
    tools=[check_weather_forecast]
)

# --- STEP 3: Define the Coordinator (Root) Agent ---
# This agent manages the file and delegates to the stylist.
root_agent = Agent(
    name="travel_coordinator",
    model="gemini-2.0-flash",
    description="Orchestrates the travel planning process.",
    instruction="""
    You are the head of the Travel Planning Team.
    
    1. The user will give you a file path to a PDF.
    2. Use the 'parse_flight_pdf' tool to read the file and extract the 'Destination' and 'Date'.
    3. Once you have the destination and date, DELEGATE the task to the 'stylist_agent'.
    4. Pass the extracted destination and date clearly to the stylist.
    """,
    tools=[parse_flight_pdf],
    sub_agents=[stylist_agent] # We explicitly list the stylist as a sub-agent
)

# --- STEP 4: Execution ---
if __name__ == "__main__":
    # Create a dummy PDF for testing if it doesn't exist
    if not os.path.exists("ticket.pdf"):
        from reportlab.pdfgen import canvas
        c = canvas.Canvas("ticket.pdf")
        c.drawString(100, 750, "FLIGHT ITINERARY")
        c.drawString(100, 730, "Destination: London, UK")
        c.drawString(100, 710, "Date: 12 Nov 2024")
        c.save()
        print("Created dummy 'ticket.pdf' for testing.")

    # Run the workflow
    print("--- Starting Agent Workflow ---\n")
    response = coordinator_agent.run(
        "I have uploaded a file at 'ticket.pdf'. Please tell me what to wear."
    )
    
    print("\n--- Final Recommendation ---")
    print(response.text)
