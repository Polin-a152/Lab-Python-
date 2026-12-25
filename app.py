import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, StrictInt
class Shop:
    def __init__(self, stock):
        self.stock = dict(stock)
        self.active = {}
        self.used_ids = set()
    def reserve(self, id, sku, quantity):
        if id in self.used_ids:
            raise HTTPException(409, "duplicate_id")
        if sku not in self.stock:
            raise HTTPException(404, "unknown_sku")
        if quantity < 1:
            raise HTTPException(422, "invalid_quantity")
        if quantity > self.stock[sku]:
            raise HTTPException(409, "insufficient_stock")
        self.stock[sku] -= quantity
        self.active[id] = (sku, quantity)
        self.used_ids.add(id)
    def cancel(self, id):
        if id not in self.active:
            raise HTTPException(404, "not_active")
        sku, quantity = self.active.pop(id)
        self.stock[sku] += quantity
    def state(self):
        return {"available": self.stock, "active_ids": sorted(self.active)}
class Reservation(BaseModel):
    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: str
    quantity: StrictInt
with open(os.getenv("APP_CONFIG", "examples/config.json"), encoding="utf-8") as file:
    shop = Shop(json.load(file)["stock"])
app = FastAPI()
@app.post("/reservations", status_code=201)
def create_reservation(data: Reservation):
    shop.reserve(data.id, data.sku, data.quantity)
    return {"id": data.id}
@app.delete("/reservations/{id}", status_code=204)
def delete_reservation(id: str):
    shop.cancel(id)
@app.get("/state")
def get_state():
    return shop.state()
