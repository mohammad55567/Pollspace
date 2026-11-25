
import datetime
from django.db import models
from django.utils import timezone
from django.contrib import admin
from django.conf import settings


class Question(models.Model):
    question_text = models.CharField(max_length=200)
    pub_date = models.DateTimeField("date published")

    # Check if the poll was published in the last 24 hours.
    @admin.display(
        boolean=True,
        ordering="pub_date",
        description="Published recently?",
    )
    def was_published_recently(self):
        now = timezone.now()
        return now - datetime.timedelta(days=1) <= self.pub_date <= now

    def __str__(self):
        return self.question_text

    # Add up the votes from all choices.
    def total_votes(self):
        return sum(
            choice.votes for choice in self.choice_set.all()
        )


class Choice(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE
    )
    choice_text = models.CharField(max_length=200)
    votes = models.IntegerField(default=0)

    def __str__(self):
        return self.choice_text


class Comment(models.Model):
    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="comments"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    # Track whether the comment or reply has been edited.
    is_edited = models.BooleanField(default=False)

    # Admins can hide comments without deleting them.
    is_visible = models.BooleanField(default=True)

    # Keep all replies under the original comment.
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies"
    )

    # Track which comment or reply someone is answering.
    reply_to = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="direct_replies"
    )

    def __str__(self):
        return f"{self.user.username}: {self.text[:30]}"


class Vote(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE
    )

    # Allow only one vote per user for each poll.
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "question"],
                name="one_vote_per_user_per_poll"
            )
        ]


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # Save uploaded photos in the profile_pictures folder.
    image = models.ImageField(
        upload_to="profile_pictures/",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username}'s Profile"


class CommentReaction(models.Model):
    REACTION_CHOICES = [
        ("like", "👍 Like"),
        ("love", "❤️ Love"),
        ("laugh", "😂 Laugh"),
        ("wow", "😮 Wow"),
        ("sad", "😢 Sad"),
        ("angry", "😡 Angry"),
        ("dislike", "👎 Dislike"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name="reactions"
    )

    reaction = models.CharField(
        max_length=7,
        choices=REACTION_CHOICES
    )

    # Each user can react only once to a comment or reply.
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "comment"],
                name="one_reaction_per_user_per_comment"
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.reaction}"
