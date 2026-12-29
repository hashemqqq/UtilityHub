
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates
from app.routers.x import router as x_router
from app.routers.images import router as images_router
from app.routers.documents import router as documents_router
from app.routers.youtube import router as youtube_router


app = FastAPI(title="UtilityHub")

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")

app.include_router(documents_router)
app.include_router(images_router)
app.include_router(youtube_router)
app.include_router(x_router)

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )
