
from django.db.models import F, Sum, Prefetch, Count, Q
from django.db.models.functions import Coalesce
from django.db import transaction, IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views import generic
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.views.decorators.http import require_POST
from django.http import JsonResponse



from .models import Choice, Question, Vote, Comment, Profile, CommentReaction
from .forms import CommentForm, EditProfileForm, ProfilePictureForm


# Show published polls with search and sorting.
class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        questions = Question.objects.filter(
            pub_date__lte=timezone.now()
        )

        search = self.request.GET.get("search", "").strip()
        sort = self.request.GET.get("sort", "newest")

        if search:
            questions = questions.filter(
                question_text__icontains=search
            )

        if sort == "oldest":
            questions = questions.order_by(
                "pub_date", "id"
            )

        elif sort == "popular":
            questions = questions.annotate(
                vote_count=Coalesce(
                    Sum("choice__votes"), 0
                )
            ).order_by(
                "-vote_count", "-pub_date"
            )

        else:
            questions = questions.order_by(
                "-pub_date"
            )

        # Show five polls on the default homepage.
        if not search and sort == "newest":
            questions = questions[:5]

        return questions

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        voted_question_ids = set()

        if self.request.user.is_authenticated:
            voted_question_ids = set(
                Vote.objects.filter(
                    user=self.request.user
                ).values_list(
                    "question_id", flat=True
                )
            )

        # Check which polls the user has voted on.
        for question in context["latest_question_list"]:
            question.has_user_voted = (
                question.id in voted_question_ids
            )

        context["search_query"] = self.request.GET.get(
            "search", ""
        )

        context["sort_by"] = self.request.GET.get(
            "sort", "newest"
        )

        return context


# Load visible comments and replies together.
def get_poll_queryset(user=None):

    # Include reaction totals and the current user's reaction.
    def with_reactions(queryset):
        queryset = queryset.annotate(
            total_reactions=Count("reactions"),



            like_count=Count(
                "reactions",
                filter=Q(reactions__reaction="like")
            ),
            love_count=Count(
                "reactions",
                filter=Q(reactions__reaction="love")
            ),
            laugh_count=Count(
                "reactions",
                filter=Q(reactions__reaction="laugh")
            ),
            wow_count=Count(
                "reactions",
                filter=Q(reactions__reaction="wow")
            ),
            sad_count=Count(
                "reactions",
                filter=Q(reactions__reaction="sad")
            ),
            angry_count=Count(
                "reactions",
                filter=Q(reactions__reaction="angry")
            ),
            dislike_count=Count(
                "reactions",
                filter=Q(reactions__reaction="dislike")
            )
        )

        if user is not None and user.is_authenticated:
            queryset = queryset.prefetch_related(
                Prefetch(
                    "reactions",
                    queryset=CommentReaction.objects.filter(
                        user=user
                    ),
                    to_attr="current_user_reactions"
                )
            )

        return queryset

    visible_replies = with_reactions(
        Comment.objects.filter(
            is_visible=True,
            parent__isnull=False
        ).select_related(
            "user",
            "reply_to__user",
            "parent__user"
        ).order_by(
            "created_at", "id"
        )
    )

    # Keep replies grouped under the original comment.
    visible_comments = with_reactions(
        Comment.objects.filter(
            is_visible=True,
            parent__isnull=True
        ).select_related(
            "user"
        ).prefetch_related(
            Prefetch(
                "replies",
                queryset=visible_replies
            )
        ).order_by(
            "created_at", "id"
        )
    )

    return Question.objects.filter(
        pub_date__lte=timezone.now()
    ).prefetch_related(
        Prefetch(
            "comments",
            queryset=visible_comments
        )
    )


class DetailView(generic.DetailView):
    model = Question
    template_name = "polls/detail.html"

    def get_queryset(self):
        return get_poll_queryset(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["comment_form"] = CommentForm()
        context["has_voted"] = False

        if self.request.user.is_authenticated:
            context["has_voted"] = Vote.objects.filter(
                user=self.request.user,
                question=self.object
            ).exists()

        context["reaction_options"] = [
            ("like", "👍"),
            ("love", "❤️"),
            ("laugh", "😂"),
            ("wow", "😮"),
            ("sad", "😢"),
            ("angry", "😡"),
            ("dislike", "👎"),
        ]

        return context


# Calculate each choice's percentage of the total votes.
class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"

    def get_queryset(self):
        return Question.objects.filter(
            pub_date__lte=timezone.now()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        choices = list(self.object.choice_set.all())
        total_votes = sum(
            choice.votes for choice in choices
        )

        results = []

        for choice in choices:
            if total_votes > 0:
                percentage = round(
                    (choice.votes / total_votes) * 100, 1
                )
            else:
                percentage = 0

            results.append({
                "text": choice.choice_text,
                "votes": choice.votes,
                "percentage": percentage,
            })

        context["choice_results"] = results
        context["total_votes"] = total_votes

        return context


@login_required
@require_POST
def vote(request, question_id):
    question = get_object_or_404(
        get_poll_queryset(),
        pk=question_id
    )

    if Vote.objects.filter(
        user=request.user,
        question=question
    ).exists():
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "comment_form": CommentForm(),
                "has_voted": True,
                "error_message": "You have already voted on this poll!",
                "reaction_options": [
                    ("like", "👍"),
                    ("love", "❤️"),
                    ("laugh", "😂"),
                    ("wow", "😮"),
                    ("sad", "😢"),
                    ("angry", "😡"),
                    ("dislike", "👎"),
                ],
            }
        )

    try:
        selected_choice = question.choice_set.get(
            pk=request.POST["choice"]
        )

    except (KeyError, ValueError, Choice.DoesNotExist):
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "comment_form": CommentForm(),
                "has_voted": False,
                "error_message": "You didn't select a valid choice.",
                "reaction_options": [
                    ("like", "👍"),
                    ("love", "❤️"),
                    ("laugh", "😂"),
                    ("wow", "😮"),
                    ("sad", "😢"),
                    ("angry", "😡"),
                    ("dislike", "👎"),
                ],
            },
            status=400
        )

    try:
        # Save the vote and update its count together.
        with transaction.atomic():
            Vote.objects.create(
                user=request.user,
                question=question
            )

            selected_choice.votes = F("votes") + 1
            selected_choice.save(
                update_fields=["votes"]
            )

    except IntegrityError:
        pass

    return HttpResponseRedirect(
        reverse(
            "polls:results",
            args=(question.id,)
        )
    )


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("login")

    else:
        form = UserCreationForm()

    return render(
        request,
        "registration/register.html",
        {"form": form}
    )


@login_required
@require_POST
def add_comment(request, question_id):
    question = get_object_or_404(
        get_poll_queryset(),
        pk=question_id
    )

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.question = question
        comment.user = request.user
        comment.parent = None
        comment.reply_to = None
        comment.is_visible = True
        comment.save()

        return redirect(
            reverse(
                "polls:detail",
                args=[question.id]
            ) + "#comments"
        )

    return render(
        request,
        "polls/detail.html",
        {
            "question": question,
            "comment_form": form,
            "has_voted": Vote.objects.filter(
                user=request.user,
                question=question
            ).exists(),
            "reaction_options": [
                ("like", "👍"),
                ("love", "❤️"),
                ("laugh", "😂"),
                ("wow", "😮"),
                ("sad", "😢"),
                ("angry", "😡"),
                ("dislike", "👎"),
            ],
        },
        status=400
    )


@login_required
@require_POST
def add_reply(request, question_id, comment_id):
    question = get_object_or_404(
        Question,
        pk=question_id,
        pub_date__lte=timezone.now()
    )

    # Find the comment being replied to.
    target = get_object_or_404(
        Comment,
        pk=comment_id,
        question=question,
        is_visible=True
    )

    # Keep replies under the original comment.
    parent_comment = target.parent or target

    # Do not allow replies to hidden comments.
    if not parent_comment.is_visible:
        return redirect(
            reverse(
                "polls:detail",
                args=[question.id]
            ) + "#comments"
        )

    form = CommentForm(request.POST)

    if form.is_valid():
        reply = form.save(commit=False)
        reply.question = question
        reply.user = request.user
        reply.parent = parent_comment

        # Remember who the reply is addressed to.
        reply.reply_to = target
        reply.is_visible = True
        reply.save()

    return redirect(
        reverse(
            "polls:detail",
            args=[question.id]
        ) + "#comments"
    )


@login_required
def profile(request):
    user_votes = Vote.objects.filter(
        user=request.user
    ).select_related("question")

    user_comments = Comment.objects.filter(
        user=request.user
    ).select_related(
        "question"
    ).order_by("-created_at")

    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    context = {
        "user_votes": user_votes,
        "user_comments": user_comments,
        "total_votes": user_votes.count(),
        "total_comments": user_comments.count(),
        "user_profile": user_profile,
    }

    return render(
        request,
        "polls/profile.html",
        context
    )


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = EditProfileForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            return redirect("polls:profile")

    else:
        form = EditProfileForm(
            instance=request.user
        )

    return render(
        request,
        "polls/edit_profile.html",
        {"form": form}
    )


# Only allow users to delete their own comments.
@login_required
@require_POST
def delete_comment(request, comment_id):
    comment = get_object_or_404(
        Comment,
        id=comment_id,
        user=request.user
    )

    Question_id = comment.question_id
    comment.delete()

    if request.POST.get("from_detail") =="1":
        return redirect(
            reverse(
                "polls:detail",
                args=[Question_id]
            ) + "#comments"
        )

    return redirect("polls:profile")


# Only allow users to edit their own comments.
@login_required
def edit_comment(request, comment_id):
    comment = get_object_or_404(
        Comment,
        id=comment_id,
        user=request.user
    )

    if request.method == "POST":
        form = CommentForm(
            request.POST,
            instance=comment
        )

        if form.is_valid():
            original_text = Comment.objects.values_list(
                "text", flat=True
            ).get(pk=comment.pk)
            updated_comment = form.save(commit=False)
            if updated_comment.text != original_text:
                updated_comment.is_edited = True
            updated_comment.save()

            if request.POST.get("inline_edit") == "1":
                anchor = (
                    f"reply-{comment.id}"
                    if comment.parent_id
                    else f"comment-{comment.id}"
                )

                return redirect(
                    reverse(
                        "polls:detail",
                        args=[comment.question_id]
                    ) + f"#{anchor}"
                )

            return redirect("polls:profile")

    else:
        form = CommentForm(instance=comment)

    return render(
        request,
        "polls/edit_comment.html",
        {
            "form": form,
            "comment": comment
        }
    )


@login_required
@require_POST
def upload_profile_picture(request):
    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    form = ProfilePictureForm(
        request.POST,
        request.FILES,
        instance=user_profile
    )

    if form.is_valid():
        form.save()

        if request.POST.get("image_clear") == "on":
            messages.success(
                request,
                "Profile picture removed successfully."
            )
        else:
            messages.success(
                request,
                "Profile picture updated successfully."
            )
    else:
        messages.error(
            request,
            "Failed to update profile picture. Please ensure the file is valid."
        )

    return redirect("polls:profile")


@login_required
@require_POST
def react_to_comment(request, comment_id):
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        is_visible=True,
        question__pub_date__lte=timezone.now()
    )

    # A reply cannot receive reactions if its parent is hidden.
    if comment.parent_id and not comment.parent.is_visible:
        return redirect(
            reverse(
                "polls:detail",
                args=[comment.question_id]
            ) + "#comments"
        )

    reaction_type = request.POST.get("reaction")

    if reaction_type not in dict(CommentReaction.REACTION_CHOICES):
        return redirect(
            reverse(
                "polls:detail",
                args=[comment.question_id]
            ) + "#comments"
        )

    with transaction.atomic():
        reaction, created = (
            CommentReaction.objects.select_for_update().get_or_create(
                user=request.user,
                comment=comment,
                defaults={"reaction": reaction_type}
            )
        )

        if not created:
            if reaction.reaction == reaction_type:
                reaction.delete()
            else:
                reaction.reaction = reaction_type
                reaction.save(update_fields=["reaction"])

    return redirect(
        reverse(
            "polls:detail",
            args=[comment.question_id]
        ) + "#comments"
    )


def comment_reactions(request, comment_id):
    comment = get_object_or_404(
        Comment, id=comment_id, is_visible=True
    )

    reactions = CommentReaction.objects.filter(
        comment=comment
    ).select_related("user")

    data = {}

    for reaction in reactions:
        reaction_type = reaction.reaction

        if reaction_type not in data:
            data[reaction_type] = {
                "count": 0,
                "users": []
            }

        data[reaction_type]["count"] += 1
        data[reaction_type]["users"].append(
            reaction.user.username
        )

    return JsonResponse({"reactions": data})
