from datetime import timedelta

from sqlalchemy import case, func

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now
from utils.constants import RECENT_DAYS
from utils.errors import Forbidden, NotFound


def _percentage(part, total):
    return round((part / total) * 100, 2) if total > 0 else 0


def summary_report():
    now = utc_now()
    by_status = dict(db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all())
    by_priority = dict(db.session.execute(db.select(Task.priority, func.count()).group_by(Task.priority)).all())

    overdue_tasks = Task.query.filter(Task.overdue_clause()).all()
    overdue_list = [{
        'id': t.id,
        'title': t.title,
        'due_date': str(t.due_date),
        'days_overdue': (now - t.due_date).days
    } for t in overdue_tasks]

    since = now - timedelta(days=RECENT_DAYS)
    recent_tasks = Task.query.filter(Task.created_at >= since).count()
    recent_done = Task.query.filter(Task.status == 'done', Task.updated_at >= since).count()

    per_user = {row[0]: (row[1], row[2] or 0) for row in db.session.execute(
        db.select(Task.user_id, func.count(Task.id), func.sum(case((Task.status == 'done', 1), else_=0)))
        .where(Task.user_id.isnot(None))
        .group_by(Task.user_id)
    ).all()}
    user_stats = []
    for user in User.query.all():
        total, completed = per_user.get(user.id, (0, 0))
        user_stats.append({
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': _percentage(completed, total)
        })

    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': sum(by_status.values()),
            'total_users': User.query.count(),
            'total_categories': Category.query.count(),
        },
        'tasks_by_status': {
            'pending': by_status.get('pending', 0),
            'in_progress': by_status.get('in_progress', 0),
            'done': by_status.get('done', 0),
            'cancelled': by_status.get('cancelled', 0),
        },
        'tasks_by_priority': {
            'critical': by_priority.get(1, 0),
            'high': by_priority.get(2, 0),
            'medium': by_priority.get(3, 0),
            'low': by_priority.get(4, 0),
            'minimal': by_priority.get(5, 0),
        },
        'overdue': {
            'count': len(overdue_list),
            'tasks': overdue_list,
        },
        'recent_activity': {
            'tasks_created_last_7_days': recent_tasks,
            'tasks_completed_last_7_days': recent_done,
        },
        'user_productivity': user_stats,
    }


def user_report(user_id, actor):
    if actor.id != user_id and not actor.is_admin():
        raise Forbidden('Acesso negado')
    user = db.session.get(User, user_id)
    if not user:
        raise NotFound('Usuário não encontrado')

    tasks = Task.query.filter_by(user_id=user_id).all()
    total = len(tasks)

    def count(status):
        return sum(1 for t in tasks if t.status == status)

    done = count('done')

    return {
        'user': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': count('pending'),
            'in_progress': count('in_progress'),
            'cancelled': count('cancelled'),
            'overdue': sum(1 for t in tasks if t.is_overdue()),
            'high_priority': sum(1 for t in tasks if t.priority <= 2),
            'completion_rate': _percentage(done, total)
        }
    }
