import logging

from sqlalchemy import func
from sqlalchemy.orm import selectinload

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from services.notification_service import NotificationService
from utils.clock import utc_now
from utils.constants import DEFAULT_PRIORITY, DEFAULT_STATUS
from utils.errors import Forbidden, NotFound
from utils.validators import parse_int_arg, validate_task_fields

logger = logging.getLogger(__name__)
notifier = NotificationService()


def _find(task_id):
    task = db.session.get(Task, task_id)
    if not task:
        raise NotFound('Task não encontrada')
    return task


def _check_references(fields, actor):
    """Validates the user and category a task points to; returns the assignee (or None)."""
    assignee = None
    if fields.get('user_id'):
        if fields['user_id'] != actor.id and not actor.is_admin():
            raise Forbidden('Acesso negado')
        assignee = db.session.get(User, fields['user_id'])
        if not assignee:
            raise NotFound('Usuário não encontrado')
    if fields.get('category_id') and not db.session.get(Category, fields['category_id']):
        raise NotFound('Categoria não encontrada')
    return assignee


def list_tasks():
    tasks = db.session.scalars(
        db.select(Task).options(selectinload(Task.user), selectinload(Task.category))
    ).all()
    return [t.to_dict(with_overdue=True, with_names=True) for t in tasks]


def get_task(task_id):
    return _find(task_id).to_dict(with_overdue=True)


def create_task(data, actor):
    fields = validate_task_fields(data, creating=True)
    assignee = _check_references(fields, actor)

    defaults = {'description': '', 'status': DEFAULT_STATUS, 'priority': DEFAULT_PRIORITY}
    task = Task(**{**defaults, **fields})
    db.session.add(task)
    db.session.commit()
    logger.info('task created task_id=%s', task.id)
    if assignee and assignee.id != actor.id:
        notifier.notify_task_assigned(assignee, task)
    return task.to_dict()


def update_task(task_id, data, actor):
    task = _find(task_id)
    fields = validate_task_fields(data)
    assignee = _check_references(fields, actor)
    reassigned = assignee is not None and assignee.id != task.user_id

    for key, value in fields.items():
        setattr(task, key, value)
    task.updated_at = utc_now()
    db.session.commit()
    logger.info('task updated task_id=%s', task.id)
    if reassigned and assignee.id != actor.id:
        notifier.notify_task_assigned(assignee, task)
    return task.to_dict()


def delete_task(task_id):
    task = _find(task_id)
    db.session.delete(task)
    db.session.commit()
    logger.info('task deleted task_id=%s', task_id)
    return {'message': 'Task deletada com sucesso'}


def search_tasks(args):
    query = Task.query

    text = args.get('q', '')
    if text:
        query = query.filter(db.or_(Task.title.like(f'%{text}%'), Task.description.like(f'%{text}%')))
    if args.get('status'):
        query = query.filter(Task.status == args['status'])
    if args.get('priority'):
        query = query.filter(Task.priority == parse_int_arg(args['priority'], 'Prioridade'))
    if args.get('user_id'):
        query = query.filter(Task.user_id == parse_int_arg(args['user_id'], 'user_id'))

    return [t.to_dict() for t in query.all()]


def task_stats():
    by_status = dict(db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all())
    total = sum(by_status.values())
    done = by_status.get('done', 0)
    overdue = db.session.scalar(db.select(func.count()).select_from(Task).where(Task.overdue_clause()))

    return {
        'total': total,
        'pending': by_status.get('pending', 0),
        'in_progress': by_status.get('in_progress', 0),
        'done': done,
        'cancelled': by_status.get('cancelled', 0),
        'overdue': overdue,
        'completion_rate': round((done / total) * 100, 2) if total > 0 else 0
    }
