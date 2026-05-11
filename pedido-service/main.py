from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.router import router
import uvicorn

app = FastAPI(title="API de Pedidos", description="API para pedidos")

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins= ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"mensaje": "¡Hola, Api working"}

app.include_router(router)

if __name__ == "__main__":
    
    uvicorn.run(app, host="[IP_ADDRESS]", port=8010)