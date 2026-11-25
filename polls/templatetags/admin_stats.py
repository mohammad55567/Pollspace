
from django import template
from django.contrib.auth import get_user_model
from django.db.models import Sum

from polls.models import Question, Choice, Comment

register = template.Library()


@register.simple_tag
def pollspace_stats():
    # Get the main statistics for the admin dashboard.
    return {
        "total_polls": Question.objects.count(),
        "total_users": get_user_model().objects.count(),
        "total_votes": Choice.objects.aggregate(
            total=Sum("votes")
        )["total"] or 0,
        "total_comments": Comment.objects.count(),

        # Get the five most recent comments with their users and polls.
        "recent_comments": Comment.objects.select_related(
            "user", "question"
        ).order_by("-created_at")[:5],
    }


@register.simple_tag
def pollspace_vote_chart():

    # Get the five polls with the most votes.
    questions = Question.objects.annotate(
        total=Sum("choice__votes")
    ).order_by("-total", "-pub_date")[:5]

    chart_data = []

    for question in questions:

        choices = list(question.choice_set.all())
        total_votes = question.total or 0

        choice_results = []

        for choice in choices:

            if total_votes > 0:
                percentage = round(
                    (choice.votes / total_votes) * 100, 1
                )
            else:
                percentage = 0

            choice_results.append({
                "name": choice.choice_text,
                "votes": choice.votes,
                "percentage": percentage,
            })

        chart_data.append({
            "name": question.question_text,
            "votes": total_votes,
            "choices": choice_results,
        })

    return chart_data
