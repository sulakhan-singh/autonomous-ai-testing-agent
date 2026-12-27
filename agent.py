"""Plan and execute a supported local shopping scenario."""
import argparse
import asyncio
import os
import json
import re
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field
from llm import model_json

PRODUCTS = ["Canvas Backpack", "Travel Mug", "Desk Notebook"]
class Step(BaseModel):
    action: Literal["enter", "search", "add", "cart", "verify"]
    product: str = ""

class Plan(BaseModel):
    steps: list[Step] = Field(min_length=1, max_length=12)

def plan_instruction(instruction):
    raw = model_json("Generate a plan with steps containing action (enter, search, add, cart, verify) and product. Use only catalog products: " + ", ".join(PRODUCTS), {"instruction": instruction})
    if raw is not None:
        plan = Plan.model_validate(raw)
        mode = "model"
    else:
        product = next((p for p in PRODUCTS if p.lower() in instruction.lower()), None)
        if not product:
            raise ValueError("Mention a catalog product: " + ", ".join(PRODUCTS))
        plan = Plan(steps=[Step(action=a, product=product) for a in ["enter","search","add","cart","verify"]])
        mode = "local parser"
    for step in plan.steps:
        if step.action in ("search", "add", "verify") and step.product not in PRODUCTS:
            raise ValueError("A catalog product is required")
    return plan, mode

async def execute(plan, evidence):
    from playwright.async_api import async_playwright, expect
    from demo import start_shop
    server, url = start_shop()
    logs = []
    evidence.mkdir(parents=True, exist_ok=True)
    try:
        async with async_playwright() as playwright:
            browser = await playwright.chromium.launch(executable_path=os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH'))
            page = await browser.new_page()
            await page.goto(url)
            try:
                for index, step in enumerate(plan.steps):
                    if step.action == "enter":
                        await page.locator("#enter").click()
                    elif step.action == "search":
                        await page.locator("#search").fill(step.product)
                    elif step.action == "add":
                        await page.locator("article").filter(has_text=step.product).get_by_role("button", name="Add to cart").click()
                    elif step.action == "cart":
                        await page.locator("#cart-button").click()
                    elif step.action == "verify":
                        await expect(page.locator("#cart-items")).to_contain_text(step.product)
                    await page.screenshot(path=str(evidence / f"step-{index}.png"))
                    logs.append({"step": step.action, "status": "passed"})
            except Exception as exc:
                logs.append({"step": step.action, "status": "failed", "error": str(exc)})
            await browser.close()
    finally:
        server.shutdown()
        server.server_close()
    return logs

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("instruction")
    args = parser.parse_args()
    plan, mode = plan_instruction(args.instruction)
    print(json.dumps(plan.model_dump(), indent=2, ensure_ascii=True))
    if input("Execute this local demo plan? [y/N] ").lower() != "y":
        raise SystemExit("Execution cancelled.")
    folder = Path("reports")
    logs = asyncio.run(execute(plan, folder / "evidence"))
    report = {"mode":mode,"plan":plan.model_dump(),"steps":logs}
    (folder / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

