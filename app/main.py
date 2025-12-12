from fastapi import FastAPI
from app.api import graph_routes
app = FastAPI(title='Mini Workflow Engine')
app.include_router(graph_routes.router)
