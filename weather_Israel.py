import asyncio
from mcp.server.fastmcp import FastMCP
from playwright.async_api import async_playwright, Browser, Page

mcp = FastMCP("WeatherIsrael")

browser_instance: Browser | None = None
page_instance: Page | None = None
playwright_instance = None

async def get_page() -> Page:
    global browser_instance, page_instance, playwright_instance

    if playwright_instance is None:
        playwright_instance = await async_playwright().start()

    if browser_instance is None:
        browser_instance = await playwright_instance.chromium.launch(
            headless=False
        )

    if page_instance is None or page_instance.is_closed():
        page_instance = await browser_instance.new_page()

    return page_instance

@mcp.tool()
async def open_weather_forecast_israel() -> str:
    """פותח את דפדפן האינטרנט ומנווט לאתר תחזית מזג האוויר בישראל."""
    try:
        page = await get_page()
        await page.goto("https://www.weather2day.co.il/forecast")
        return "הדפדפן נפתח בהצלחה ונווט לאתר Weather2Day."
    except Exception as e:
        return f"שגיאה בפתיחת האתר: {str(e)}"

@mcp.tool()
async def enter_weather_forecast_city_israel(city_name: str) -> str:
    """מזין את שם העיר המבוקשת בשדה החיפוש באתר."""
    try:
        page = await get_page()
        search_input = page.locator(
            "input[placeholder*='חיפוש'], input[type='search'], #search_input"
        ).first
        await search_input.fill(city_name)
        await asyncio.sleep(1)
        return f"שם העיר '{city_name}' הוזן בהצלחה בשדה החיפוש."
    except Exception as e:
        return f"שגיאה בהזנת שם העיר: {str(e)}"

@mcp.tool()
async def select_weather_forecast_city_israel() -> str:
    """בוחר את התוצאה הראשונה מהרשימה הנפתחת שנפתחה בעקבות החיפוש."""
    try:
        page = await get_page()
        first_option = page.locator(".autocomplete-suggestions div, .dropdown-menu li, .ui-menu-item").first
        await first_option.click()
        await page.wait_for_load_state("networkidle")
        return "העיר נבחרה בהצלחה והדף של התחזית נטען."
    except Exception as e:
        return f"שגיאה בבחירת העיר מהרשימה: {str(e)}"

@mcp.tool()
async def extract_weather_page_content() -> str:
    """מחלץ את תוכן הטקסט מהעמוד הנוכחי בדפדפן עבור ה-LLM."""
    try:
        page = await get_page()
        content = await page.inner_text("body")
        lines = [line.strip() for line in content.splitlines() if line.strip()]
        cleaned_text = "\n".join(lines)
        return cleaned_text[:4000]
    except Exception as e:
        return f"שגיאה בחילוץ תוכן הדף: {str(e)}"

if __name__ == "__main__":
    mcp.run()
