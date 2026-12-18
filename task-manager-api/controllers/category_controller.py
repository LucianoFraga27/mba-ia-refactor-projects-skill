from sqlalchemy import func

from database import db
from models.category import Category
from models.task import Task
from utils.constants import DEFAULT_COLOR
from utils.errors import AppError, NotFound
from utils.validators import validate_category_fields


def _find(cat_id):
    cat = db.session.get(Category, cat_id)
    if not cat:
        raise NotFound('Categoria não encontrada')
    return cat


def list_categories():
    counts = dict(db.session.execute(
        db.select(Task.category_id, func.count()).where(Task.category_id.isnot(None)).group_by(Task.category_id)
    ).all())
    return [{**c.to_dict(), 'task_count': counts.get(c.id, 0)} for c in Category.query.all()]


def create_category(data):
    fields = validate_category_fields(data)
    if not fields.get('name'):
        raise AppError('Nome é obrigatório')
    category = Category(
        name=fields['name'],
        description=fields.get('description') or '',
        color=fields.get('color') or DEFAULT_COLOR,
    )
    db.session.add(category)
    db.session.commit()
    return category.to_dict()


def update_category(cat_id, data):
    cat = _find(cat_id)
    for key, value in validate_category_fields(data).items():
        setattr(cat, key, value)
    db.session.commit()
    return cat.to_dict()


def delete_category(cat_id):
    cat = _find(cat_id)
    db.session.delete(cat)
    db.session.commit()
    return {'message': 'Categoria deletada'}
