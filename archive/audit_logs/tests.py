from django.contrib.auth import get_user_model
from django.test import TestCase

from demo.models import Article

from .middleware import run_as
from .models import Action, AuditLog


class AuditLogMixinTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("alice", password="pw")
        self._run_as = run_as(self.user)
        self._run_as.__enter__()
        self.addCleanup(self._run_as.__exit__, None, None, None)

    def test_create_logs_all_fields_with_no_old_value(self):
        article = Article.objects.create(title="Hello", body="World")
        log = AuditLog.objects.get(action=Action.CREATE, object_id=article.pk)
        self.assertEqual(log.user, self.user)
        self.assertIsNone(log.changes["title"]["old"])
        self.assertEqual(log.changes["title"]["new"], "Hello")

    def test_update_logs_only_changed_fields(self):
        article = Article.objects.create(title="Hello", body="World")
        article.title = "Updated"
        article.save()
        log = AuditLog.objects.get(action=Action.UPDATE, object_id=article.pk)
        self.assertEqual(set(log.changes.keys()), {"title"})
        self.assertEqual(log.changes["title"], {"old": "Hello", "new": "Updated"})

    def test_delete_logs_with_empty_changes(self):
        article = Article.objects.create(title="Hello", body="World")
        pk = article.pk
        article.delete()
        log = AuditLog.objects.get(action=Action.DELETE, object_id=pk)
        self.assertEqual(log.changes, {})
        self.assertEqual(log.user, self.user)
