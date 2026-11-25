
from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

app_name = "polls"

urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),

    path("<int:pk>/", views.DetailView.as_view(), name="detail"),

    path("<int:pk>/results/", views.ResultsView.as_view(), name="results"),

    path("<int:question_id>/vote/", views.vote, name="vote"),

    path("register/", views.register, name="register"),

    # Comment and reply routes.
    path(
        "<int:question_id>/comment/",
        views.add_comment,
        name="add_comment"
    ),

    path(
        "<int:question_id>/comments/<int:comment_id>/reply/",
        views.add_reply,
        name="add_reply"
    ),

    # Allow users to like or dislike comments and replies.
    path(
        "comments/<int:comment_id>/react/",
        views.react_to_comment,
        name="react_to_comment"
    ),

    # Profile settings and picture uploads.
    path("profile/", views.profile, name="profile"),

    path("profile/edit/", views.edit_profile, name="edit_profile"),

    path(
        "profile/upload-picture/",
        views.upload_profile_picture,
        name="upload_profile_picture"
    ),

    # Use Django's built-in password change view.
    path(
        "profile/change-password/",
        auth_views.PasswordChangeView.as_view(
            template_name="polls/change_password.html",
            success_url="/polls/profile/"
        ),
        name="change_password"
    ),

    # Users can edit or delete their comments.
    path(
        "comments/<int:comment_id>/delete/",
        views.delete_comment,
        name="delete_comment"
    ),

    path(
        "comments/<int:comment_id>/edit/",
        views.edit_comment,
        name="edit_comment"
    ),
    path(
        "comment/<int:comment_id>/reactions/",
        views.comment_reactions,
        name="comment_reactions",
    ),
]
