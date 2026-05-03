from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright
import asyncio

# Initialize FastMCP server
mcp = FastMCP("weather-Israel")

FORECAST_URL = "https://www.weather2day.co.il/forecast"

# Global dictionary to maintain browser state
browser_state = {
    "browser": None,
    "context": None,
    "page": None,
    "playwright": None
}

async def ensure_browser():
    """Ensures the browser is launched and a page is available."""
    if browser_state["page"] is None:
        browser_state["playwright"] = await async_playwright().start()
        browser_state["browser"] = await browser_state["playwright"].chromium.launch(headless=False)
        browser_state["context"] = await browser_state["browser"].new_context()
        browser_state["page"] = await browser_state["context"].new_page()
    return browser_state["page"]

@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """
    Opens the browser and navigates to the Israeli weather forecast website.
    """
    page = await ensure_browser()
    await page.goto(FORECAST_URL)
    return f"Successfully navigated to {FORECAST_URL}"

@mcp.tool()
async def enter_weather_forecast_city_israel(city_name: str) -> str:
    """
    Types the city name into the search field on the weather page.
    """
    page = await ensure_browser()
    
    # Selector for the search input field
    search_input_selector = "input#city_search_forecast"
    
    await page.wait_for_selector(search_input_selector)
    await page.fill(search_input_selector, city_name)
    return f"Entered city: {city_name} into the search field."

@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    page = await ensure_browser()
    list_container_id = "#city_search_forecastautocomplete-list"
    first_item_selector = f"{list_container_id} div"
    
    try:
        await page.wait_for_selector(list_container_id, state="visible", timeout=5000)
        
        # כאן אנחנו מחכים לניווט שקורה בעקבות הלחיצה
        async with page.expect_navigation(wait_until="networkidle"):
            await page.click(first_item_selector, force=True)
        
        return "The city was selected and the forecast page has finished loading."
    except Exception as e:
        return f"Error during selection or loading: {str(e)}" 
       

@mcp.tool()
async def get_forecast_data_israel() -> str:
    """
    Extracts the weather information from the current page so the LLM can answer.
    """
    page = await ensure_browser()
    
    # חילוץ הטקסט מהדף. אפשר להתמקד בסלקטור מסוים אם רוצים, 
    # אבל body נותן הכל וה-LLM כבר יסתדר עם זה.
    try:
        # מחכה שאלמנט שמכיל תחזית יופיע (למשל טמפרטורה)
        await page.wait_for_selector(".temp-info, body", timeout=5000)
        
        content = await page.inner_text("body")
        
        # ניקוי בסיסי של רווחים כדי לחסוך בטוקנים
        clean_content = " ".join(content.split())
        
        # מחזירים רק את תחילת הדף (בד"כ שם כל המידע הרלוונטי)
        return f"Current page content: {clean_content[:3000]}"
    except Exception as e:
        return f"Failed to extract data: {str(e)}"
           
def main():
    # Run the server using STDIO transport
    mcp.run(transport="stdio")

if __name__ == "__main__":
    main()