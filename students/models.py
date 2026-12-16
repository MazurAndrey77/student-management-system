from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
class Subject(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField('Назва', max_length=150)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['user','name'], name='unique_user_subject')]
    def __str__(self): return self.name
class Schedule(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Дисципліна")
    date = models.DateField('Дата')
    start_time = models.TimeField('Початок')
    end_time = models.TimeField('Кінець')
    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError('Кінець заняття має бути після початку.')
class Task(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Дисципліна")
    title = models.CharField('Назва', max_length=200)
    description = models.TextField('Опис', blank=True)
    deadline = models.DateTimeField('Дедлайн')
    status = models.CharField('Статус', max_length=12, choices=[('pending','Заплановано'),('done','Виконано')], default='pending')
class Grade(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, verbose_name="Дисципліна")
    value = models.PositiveSmallIntegerField('Оцінка', validators=[MinValueValidator(0),MaxValueValidator(100)])
    date = models.DateField('Дата')
    comment = models.CharField('Коментар', max_length=250, blank=True)
