from  fastapi import FastAPI

def create_app() -> FastAPI:
    app = FastAPI()
    return app


app = create_app()

#健康检查
@app.get("/health_check")
async def health_check():
    return {"status": "ok"}

@app.get("/ping")
def ping():
    return {"msg": "pong"}
def run():
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)