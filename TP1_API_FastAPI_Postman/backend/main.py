import os
import django

# Django est utilisé seulement pour son ORM : on le configure avant d'importer le modèle
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "university.settings")
django.setup()
from students.models import Student

from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, ConfigDict

app = FastAPI(title="universityapi")


# --- Schémas Pydantic : ce que l'API accepte en entrée ---

class StudentCreate(BaseModel):
    """Utilisé pour POST (création) et PUT (remplacement complet)."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=150)
    date_of_birth: date | None = None
    sexe: Literal["F", "M"]


class StudentUpdate(BaseModel):
    """Utilisé pour PATCH : tous les champs sont facultatifs."""
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str | None = Field(default=None, min_length=1,
                             max_length=150)
    date_of_birth: date | None = None
    sexe: Literal["F", "M"] | None = None


# --- Fonctions utilitaires ---

def student_data(student):
    """Format de réponse commun à tous les endpoints qui renvoient un étudiant."""
    return {"id": student.id, "name": student.name,
            "date_of_birth": student.date_of_birth,
            "sexe": student.sexe}


def find_student(student_id):
    """Cherche un étudiant par son id, renvoie une 404 s'il n'existe pas."""
    try:
        return Student.objects.get(id=student_id)
    except Student.DoesNotExist:
        raise HTTPException(status_code=404,
                            detail="Student not found")


# --- Endpoints ---

@app.get("/")
def root():
    return {"message": "Hello World"}


@app.get("/students")
def get_students():
    students = Student.objects.order_by("id").values()
    return list(students)


@app.get("/students/{student_id}")
def get_student(student_id: int):
    return student_data(find_student(student_id))


@app.post("/students", status_code=201)
def create_student(data: StudentCreate):
    student = Student(name=data.name,
                      date_of_birth=data.date_of_birth,
                      sexe=data.sexe)
    student.save()
    return student_data(student)


@app.put("/students/{student_id}")
def update_student(student_id: int, data: StudentCreate):
    student = find_student(student_id)
    student.name = data.name
    student.date_of_birth = data.date_of_birth
    student.sexe = data.sexe
    student.save()
    return student_data(student)


@app.patch("/students/{student_id}")
def patch_student(student_id: int, data: StudentUpdate):
    student = find_student(student_id)
    # On ne garde que les champs vraiment envoyés par le client
    changes = data.model_dump(exclude_unset=True)
    for key in ("name", "sexe"):
        if key in changes and changes[key] is None:
            raise HTTPException(status_code=422,
                                detail=f"{key} cannot be null")
    for key, value in changes.items():
        setattr(student, key, value)
    if changes:
        student.save(update_fields=list(changes))
    return student_data(student)


@app.delete("/students/{student_id}", status_code=204)
def delete_student(student_id: int):
    student = find_student(student_id)
    student.delete()
    return Response(status_code=204)
