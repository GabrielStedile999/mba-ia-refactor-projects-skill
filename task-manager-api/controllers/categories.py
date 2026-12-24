from models import Category, repository
from services.validation import category_fields

from controllers.http import body


def index():
    return [
        dict(item.to_dict(), task_count=count)
        for item, count in repository.with_counts(Category)
    ]


def create():
    fields = category_fields(body(), creating=True)
    return repository.save(Category(), fields).to_dict(), 201


def update(cat_id):
    category = repository.require(Category, cat_id)
    return repository.save(category, category_fields(body())).to_dict()


def delete(cat_id):
    repository.delete(repository.require(Category, cat_id))
    return {"message": "Categoria deletada"}
