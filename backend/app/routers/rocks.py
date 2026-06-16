"""Rock CRUD and identify endpoints."""

import uuid
from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app import crud
from app.database import BACKEND_DIR, get_db
from app.schemas import RockResponse

router = APIRouter(prefix="/rocks", tags=["rocks"])

UPLOADS_DIR = BACKEND_DIR / "uploads"
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def _empty_to_none(value: str | None) -> str | None:
    if value is None or value.strip() == "":
        return None
    return value


def _validate_image(file: UploadFile) -> None:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Image must be JPEG, PNG, or WebP",
        )


async def _save_image(file: UploadFile) -> str:
    _validate_image(file)
    extension = MIME_TO_EXT[file.content_type]
    filename = f"{uuid.uuid4()}{extension}"
    destination = UPLOADS_DIR / filename
    contents = await file.read()
    destination.write_bytes(contents)
    return filename


def _delete_image_file(filename: str | None) -> None:
    if not filename:
        return
    path = UPLOADS_DIR / filename
    if path.is_file():
        path.unlink()


@router.get("", response_model=list[RockResponse])
def list_rocks(
    search: str | None = Query(None),
    sort: Literal["name", "created_at"] = Query("created_at"),
    order: Literal["asc", "desc"] = Query("desc"),
    db: Session = Depends(get_db),
):
    return crud.get_rocks(db, search=search, sort=sort, order=order)


@router.get("/{rock_id}", response_model=RockResponse)
def get_rock(rock_id: int, db: Session = Depends(get_db)):
    rock = crud.get_rock(db, rock_id)
    if rock is None:
        raise HTTPException(status_code=404, detail="Rock not found")
    return rock


@router.post("", response_model=RockResponse, status_code=201)
async def create_rock(
    name: str = Form(...),
    description: str | None = Form(None),
    chemical_composition: str | None = Form(None),
    identified_class: str | None = Form(None),
    identification_confidence: float | None = Form(None),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    image_filename = None
    if image is not None and image.filename:
        image_filename = await _save_image(image)

    rock = crud.create_rock(
        db,
        {
            "name": name.strip(),
            "description": _empty_to_none(description),
            "chemical_composition": _empty_to_none(chemical_composition),
            "identified_class": _empty_to_none(identified_class),
            "identification_confidence": identification_confidence,
            "image_filename": image_filename,
        },
    )
    return rock


@router.put("/{rock_id}", response_model=RockResponse)
async def update_rock(
    rock_id: int,
    name: str | None = Form(None),
    description: str | None = Form(None),
    chemical_composition: str | None = Form(None),
    identified_class: str | None = Form(None),
    identification_confidence: float | None = Form(None),
    image: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    rock = crud.get_rock(db, rock_id)
    if rock is None:
        raise HTTPException(status_code=404, detail="Rock not found")

    updates: dict = {}
    if name is not None:
        updates["name"] = name.strip()
    if description is not None:
        updates["description"] = _empty_to_none(description)
    if chemical_composition is not None:
        updates["chemical_composition"] = _empty_to_none(chemical_composition)
    if identified_class is not None:
        updates["identified_class"] = _empty_to_none(identified_class)
    if identification_confidence is not None:
        updates["identification_confidence"] = identification_confidence

    if image is not None and image.filename:
        new_filename = await _save_image(image)
        _delete_image_file(rock.image_filename)
        updates["image_filename"] = new_filename

    if not updates:
        return rock

    return crud.update_rock(db, rock, updates)


@router.delete("/{rock_id}", status_code=204)
def delete_rock(rock_id: int, db: Session = Depends(get_db)):
    rock = crud.get_rock(db, rock_id)
    if rock is None:
        raise HTTPException(status_code=404, detail="Rock not found")

    _delete_image_file(rock.image_filename)
    crud.delete_rock(db, rock)


@router.post("/identify")
async def identify_rock(image: UploadFile = File(...)):
    # TODO: Implement ML identification via ml_service (Phase 2).
    # Save upload to a temp file, extract features, run crystal_rf_v1.joblib,
    # and return { predicted_class, confidence, all_probs } without saving.
    raise HTTPException(status_code=501, detail="Rock identification not implemented yet")
