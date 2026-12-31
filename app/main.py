from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from app import db

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


class NewMenuItem(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(gt=0, max_digits=8, decimal_places=2)


class MenuItem(NewMenuItem):
    id: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.create_table()
    yield


app = FastAPI(title="Menuboard", lifespan=lifespan)


@app.get("/health")
def health() -> dict:
    if not db.is_reachable():
        raise HTTPException(status_code=503, detail="Database is not reachable")
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def menu_page(request: Request):
    return templates.TemplateResponse(request, "menu.html", {"items": db.list_items()})


@app.get("/api/menu")
def list_menu() -> list[MenuItem]:
    return db.list_items()


@app.post("/api/menu", status_code=201)
def add_menu_item(item: NewMenuItem) -> MenuItem:
    return db.add_item(item.name, item.price)


@app.delete("/api/menu/{item_id}", status_code=204)
def delete_menu_item(item_id: int) -> None:
    if not db.delete_item(item_id):
        raise HTTPException(status_code=404, detail="Menu item not found")
