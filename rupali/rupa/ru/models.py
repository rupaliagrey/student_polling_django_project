from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL  # Usually 'auth.User'

class Question(models.Model):
    question_text = models.CharField(max_length=255)
    pub_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question_text


class Choice(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name='choices'
    )
    choice_text = models.CharField(max_length=255)
    votes = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.choice_text


class Vote(models.Model):
    # Track which user voted on which question
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    voted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # 🚀 prevents the same user from voting on the same question twice
        unique_together = ('user', 'question')

    def __str__(self):
        return f"{self.user} → {self.question}"
