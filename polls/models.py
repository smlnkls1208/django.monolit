from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from datetime import timedelta


class AdvUser(AbstractUser):
    photo = models.ImageField(
        upload_to='photos/',
        blank=False,  # ← ОБЯЗАТЕЛЬНО
        null=False,
        verbose_name="Аватар"
    )
    is_activated = models.BooleanField(default=True, db_index=True, verbose_name="Прошёл активацию?")
    send_messages = models.BooleanField(default=True, verbose_name="Оповещать при новых комментариях?")

    class Meta(AbstractUser.Meta):
        pass


class Question(models.Model):
    title = models.CharField(max_length=100, verbose_name="Заголовок")
    question_text = models.CharField(max_length=100, verbose_name="Вопрос")
    description = models.CharField(max_length=255, verbose_name="Описание")
    photo = models.ImageField(upload_to='photos/', blank=True, null=True, verbose_name="Фото к вопросу")
    pub_date = models.DateTimeField('Дата публикации', default=timezone.now)
    expires_at = models.DateTimeField('Время окончания', help_text="После этого времени вопрос исчезнет с публичной страницы")
    author = models.ForeignKey(AdvUser, on_delete=models.CASCADE, verbose_name="Автор")

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(days=7)
        super().save(*args, **kwargs)

    def is_active(self):
        return timezone.now() < self.expires_at

    def __str__(self):
        return self.title


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    choice_text = models.CharField(max_length=200, verbose_name="Вариант ответа")

    def __str__(self):
        return self.choice_text


class Vote(models.Model):
    user = models.ForeignKey(AdvUser, on_delete=models.CASCADE, verbose_name="Пользователь")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, verbose_name="Вопрос")
    choice = models.ForeignKey(Choice, on_delete=models.CASCADE, verbose_name="Выбор")

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'question')
        verbose_name = "Голос"
        verbose_name_plural = "Голоса"

    def __str__(self):
        return f"{self.user} → {self.question}: {self.choice}"