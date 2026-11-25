
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.db.models import Sum, Count
from django.urls import reverse, path
from django.utils.html import format_html
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse

from .models import Choice, Question, Comment


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 3


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    change_list_template = "admin/polls/question/change_list.html"

    list_display = [
        "question_text",
        "pub_date",
        "publication_status",
        "total_votes",
        "view_results",
    ]

    search_fields = ["question_text"]
    list_filter = ["pub_date"]
    ordering = ["-pub_date"]
    list_per_page = 20

    fieldsets = [
        (None, {"fields": ["question_text"]}),
        (
            "Date information",
            {
                "fields": ["pub_date"],
                "classes": ["collapse"],
            },
        ),
    ]

    inlines = [ChoiceInline]

    # Add a custom admin page for viewing poll results.
    def get_urls(self):
        custom_urls = [
            path(
                "<int:question_id>/results/",
                self.admin_site.admin_view(self.admin_results_view),
                name="polls_question_results",
            ),
        ]
        return custom_urls + super().get_urls()

    def admin_results_view(self, request, question_id):
        question = get_object_or_404(
            Question,
            pk=question_id,
        )

        choices = list(question.choice_set.all())
        total_votes = sum(choice.votes for choice in choices)

        results = []

        # Calculate the percentage of votes for each choice.
        for choice in choices:
            percentage = (
                round(choice.votes / total_votes * 100, 1)
                if total_votes
                else 0
            )

            results.append({
                "text": choice.choice_text,
                "votes": choice.votes,
                "percentage": percentage,
            })

        context = {
            **self.admin_site.each_context(request),
            "title": "Poll Results",
            "opts": self.model._meta,
            "question": question,
            "results": results,
            "total_votes": total_votes,
            "total_choices": len(choices),
            "is_published": question.pub_date <= timezone.now(),
            "questions_url": reverse("admin:polls_question_changelist"),
        }

        return TemplateResponse(
            request,
            "admin/polls/question/results.html",
            context,
        )

    # Check whether the poll is published or scheduled.
    @admin.display(description="Status", ordering="pub_date")
    def publication_status(self, obj):
        published = obj.pub_date <= timezone.now()
        status = "Published" if published else "Scheduled"
        css_class = (
            "poll-status-published"
            if published
            else "poll-status-scheduled"
        )

        return format_html(
            '<span class="poll-status {}">{}</span>',
            css_class,
            status,
        )

    @admin.display(description="Total Votes")
    def total_votes(self, obj):
        votes = obj.choice_set.aggregate(
            total=Sum("votes")
        )["total"] or 0

        return format_html(
            '<span class="poll-vote-badge">{} votes</span>',
            votes,
        )

    @admin.display(description="Results")
    def view_results(self, obj):
        if obj.pub_date > timezone.now():
            return format_html(
                '<span class="poll-results-disabled">{}</span>',
                "Not available yet",
            )

        url = reverse(
            "admin:polls_question_results",
            args=[obj.pk],
        )

        return format_html(
            '<a class="poll-results-button" href="{}">View Results</a>',
            url,
        )


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    change_list_template = "admin/polls/comment/change_list.html"

    list_display = [
        "user",
        "short_comment",
        "comment_type",
        "reply_to",
        "question",
        "visibility_status",
        "created_at",
    ]

    search_fields = [
        "user__username",
        "text",
        "question__question_text",
        "parent__user__username",
    ]

    list_filter = ["is_visible", "created_at"]
    ordering = ["-created_at"]
    list_per_page = 20

    readonly_fields = [
        "user",
        "question",
        "parent",
        "created_at",
    ]

    list_select_related = ["user", "question", "parent"]

    actions = ["show_comments", "hide_comments"]

    @admin.display(description="Comment")
    def short_comment(self, obj):
        if len(obj.text) > 60:
            return obj.text[:60] + "..."
        return obj.text

    @admin.display(description="Type")
    def comment_type(self, obj):
        if obj.parent_id:
            return format_html(
                '<span style="background:#6366f1;color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
                "Reply",
            )

        return format_html(
            '<span style="background:#475569;color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
            "Comment",
        )

    # Link each reply to its original comment.
    @admin.display(description="Reply To")
    def reply_to(self, obj):
        if not obj.parent_id:
            return "—"

        url = reverse(
            "admin:polls_comment_change",
            args=[obj.parent_id],
        )

        return format_html(
            '<a href="{}">{}</a>',
            url,
            obj.parent.user.username,
        )

    @admin.display(description="Status", ordering="is_visible")
    def visibility_status(self, obj):
        if obj.is_visible:
            return format_html(
                '<span style="background:#166534;color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
                "Visible",
            )

        return format_html(
            '<span style="background:#92400e;color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
            "Hidden",
        )

    # Let admins show or hide multiple comments at once.
    @admin.action(description="Show selected comments")
    def show_comments(self, request, queryset):
        updated = queryset.update(is_visible=True)
        self.message_user(
            request,
            f"{updated} comment(s) are now visible.",
        )

    @admin.action(description="Hide selected comments")
    def hide_comments(self, request, queryset):
        updated = queryset.update(is_visible=False)
        self.message_user(
            request,
            f"{updated} comment(s) are now hidden.",
        )

    def has_add_permission(self, request):
        return False


User = get_user_model()


class PollSpaceUserAdmin(UserAdmin):
    list_display = [
        "user_info",
        "email",
        "staff_badge",
        "status_badge",
        "total_votes",
        "total_comments",
    ]

    search_fields = ["username", "email"]
    list_filter = ["is_staff", "is_superuser", "is_active"]

    # Count votes and comments for each user in one query.
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            pollspace_vote_count=Count("vote", distinct=True),
            pollspace_comment_count=Count("comment", distinct=True),
        )

    @admin.display(description="User", ordering="username")
    def user_info(self, obj):
        role = "Staff" if obj.is_staff else "Member"

        url = reverse(
            f"admin:{User._meta.app_label}_{User._meta.model_name}_change",
            args=[obj.pk],
        )

        return format_html(
            '<div style="display:flex;flex-direction:column;gap:4px;">'
            '<a href="{}" style="color:#a5b4fc;font-weight:700;">{}</a>'
            '<span style="color:#94a3b8;font-size:12px;">{}</span>'
            '</div>',
            url,
            obj.username,
            role,
        )

    @admin.display(description="Role", ordering="is_staff")
    def staff_badge(self, obj):
        role = "Staff" if obj.is_staff else "Member"
        color = "#6366f1" if obj.is_staff else "#475569"

        return format_html(
            '<span style="background:{};color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
            color,
            role,
        )

    @admin.display(description="Status", ordering="is_active")
    def status_badge(self, obj):
        status = "Active" if obj.is_active else "Inactive"
        color = "#166534" if obj.is_active else "#991b1b"

        return format_html(
            '<span style="background:{};color:white;padding:6px 12px;border-radius:7px;font-weight:600;">{}</span>',
            color,
            status,
        )

    @admin.display(description="Total Votes", ordering="pollspace_vote_count")
    def total_votes(self, obj):
        return obj.pollspace_vote_count

    @admin.display(description="Total Comments", ordering="pollspace_comment_count")
    def total_comments(self, obj):
        return obj.pollspace_comment_count


# Replace Django's default user admin with the PollSpace version.
admin.site.unregister(User)
admin.site.register(User, PollSpaceUserAdmin)
