"""API router registration."""

from fastapi import APIRouter, Query, Request, status

from app.api.dependencies import get_repository
from app.api.routes import imports, rooms, sections, subjects, teachers, timetables
from app.models.room import Room
from app.models.section import Section
from app.models.subject import Subject
from app.models.teacher import Teacher
from app.services.demo_data import sample_catalogue

api_router = APIRouter()
api_router.include_router(teachers.router)
api_router.include_router(subjects.router)
api_router.include_router(rooms.router)
api_router.include_router(sections.router)
api_router.include_router(imports.router)
api_router.include_router(timetables.router)

demo_router = APIRouter(prefix="/demo", tags=["demo"])


@demo_router.post("/load-sample-data", status_code=status.HTTP_201_CREATED)
async def load_sample_data(
	request: Request,
	replace_existing: bool = Query(default=False),
) -> dict[str, int | bool | str]:
	catalogue = sample_catalogue()

	teachers_repo = get_repository(request, "teachers", Teacher)
	subjects_repo = get_repository(request, "subjects", Subject)
	rooms_repo = get_repository(request, "rooms", Room)
	sections_repo = get_repository(request, "sections", Section)

	if replace_existing:
		await teachers_repo.clear()
		await subjects_repo.clear()
		await rooms_repo.clear()
		await sections_repo.clear()

	teachers = await teachers_repo.create_many(catalogue["teachers"])
	subjects = await subjects_repo.create_many(catalogue["subjects"])
	rooms = await rooms_repo.create_many(catalogue["rooms"])
	sections = await sections_repo.create_many(catalogue["sections"])

	return {
		"success": True,
		"replace_existing": replace_existing,
		"teachers": len(teachers),
		"subjects": len(subjects),
		"rooms": len(rooms),
		"sections": len(sections),
		"message": "Sample data loaded successfully.",
	}


api_router.include_router(demo_router)
