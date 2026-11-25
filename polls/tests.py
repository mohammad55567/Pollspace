
import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
import io
import tempfile

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings

from .models import Question, Choice, Comment, Vote, Profile


#  function
def create_question(question_text, days):
    time = timezone.now() + datetime.timedelta(days=days)

    return Question.objects.create(
        question_text=question_text,
        pub_date=time
    )


# TEST 1: Question model
class QuestionModelTests(TestCase):

    def test_was_published_recently_with_future_question(self):
        time = timezone.now() + datetime.timedelta(days=30)
        question = Question(pub_date=time)

        self.assertIs(
            question.was_published_recently(), False
        )

    def test_was_published_recently_with_old_question(self):
        time = timezone.now() - datetime.timedelta(days=2)
        question = Question(pub_date=time)

        self.assertIs(
            question.was_published_recently(), False
        )

    def test_was_published_recently_with_recent_question(self):
        time = timezone.now() - datetime.timedelta(hours=12)
        question = Question(pub_date=time)

        self.assertIs(
            question.was_published_recently(), True
        )


# TEST 2: Homepage
class QuestionIndexViewTests(TestCase):

    def test_no_questions(self):
        response = self.client.get(reverse("polls:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")

        self.assertQuerySetEqual(
            response.context["latest_question_list"], []
        )

    def test_past_question(self):
        question = create_question("Past question.", -30)

        response = self.client.get(reverse("polls:index"))

        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question]
        )

    def test_future_question(self):
        create_question("Future question.", 30)

        response = self.client.get(reverse("polls:index"))

        self.assertContains(response, "No polls are available.")

        self.assertQuerySetEqual(
            response.context["latest_question_list"], []
        )

    def test_future_question_and_past_question(self):
        question = create_question("Past question.", -30)
        create_question("Future question.", 30)

        response = self.client.get(reverse("polls:index"))

        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question]
        )

    def test_two_past_questions(self):
        question1 = create_question("Past question 1.", -30)
        question2 = create_question("Past question 2.", -5)

        response = self.client.get(reverse("polls:index"))

        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1]
        )


# TEST 3: Poll details
class QuestionDetailViewTests(TestCase):

    def test_future_question(self):
        question = create_question("Future question.", 5)

        url = reverse("polls:detail", args=(question.id,))
        response = self.client.get(url)

        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        question = create_question("Past Question.", -5)

        url = reverse("polls:detail", args=(question.id,))
        response = self.client.get(url)

        self.assertContains(response, question.question_text)

    
class VotingLoginTests(TestCase):

    def test_anonymous_user_cannot_vote(self):
        question = create_question("Favorite color?", -1)

        choice = Choice.objects.create(
            question=question,
            choice_text="Blue"
        )

        url = reverse("polls:vote", args=[question.id])

        response = self.client.post(
            url,
            {"choice": choice.id}
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

        choice.refresh_from_db()
        self.assertEqual(choice.votes, 0)


    
    def test_logged_in_user_can_vote(self):
        question = create_question("Favorite color?", -1)

        choice = Choice.objects.create(
            question=question,
            choice_text="Blue"
        )

        user = get_user_model().objects.create_user(
            username="testvoter",
            password="TestPassword123!"
        )

        self.client.force_login(user)

        url = reverse("polls:vote", args=[question.id])

        response = self.client.post(
            url,
            {"choice": choice.id}
        )

        self.assertRedirects(
            response,
            reverse("polls:results", args=[question.id])
        )

        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)



class CommentTests(TestCase):



    def test_logged_in_user_can_comment(self):
        question = create_question("Favorite food?", -1)

        user = get_user_model().objects.create_user(
            username="commentuser",
            password="TestPassword123!"
        )

        self.client.force_login(user)

        url = reverse(
            "polls:add_comment",
            args=[question.id]
        )

        response = self.client.post(
            url,
            {"text": "Pizza is my favorite!"}
        )

        self.assertRedirects(
            response,
            reverse("polls:detail", args=[question.id]) + "#comments"
        )

        self.assertEqual(Comment.objects.count(), 1)

        comment = Comment.objects.first()

        self.assertEqual(comment.user, user)
        self.assertEqual(comment.question, question)
        self.assertEqual(
            comment.text,
            "Pizza is my favorite!"
        )


    def test_anonymous_user_cannot_comment(self):
        question = create_question("Favorite food?", -1)

        url = reverse(
            "polls:add_comment",
            args=[question.id]
        )

        response = self.client.post(
            url,
            {"text": "This is my comment"}
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            "/accounts/login/",
            response.url
        )

        self.assertEqual(
            Comment.objects.count(),
            0
        )


class RegistrationTests(TestCase):


    def test_registration_with_different_passwords(self):
        url = reverse("polls:register")

        response = self.client.post(
            url,
            {
                "username": "invaliduser",
                "password1": "SecurePassword123!",
                "password2": "DifferentPassword123!",
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertFalse(
            get_user_model().objects.filter(
                username="invaliduser"
            ).exists()
        )

        self.assertTrue(response.context["form"].errors)


    def test_user_can_register(self):
        url = reverse("polls:register")

        response = self.client.post(
            url,
            {
                "username": "newpolluser",
                "password1": "SecureTestPass123!",
                "password2": "SecureTestPass123!",
            }
        )

        self.assertRedirects(
            response,
            reverse("login")
        )

        self.assertTrue(
            get_user_model().objects.filter(
                username="newpolluser"
            ).exists()
        )

# TEST:  Validation and Security
class ValidationSecurityTests(TestCase):

    # Test 1: Invalid voting choice
    def test_invalid_vote(self):
        question = create_question("Favorite food?", -1)

        user = get_user_model().objects.create_user(
            username="voter1",
            password="TestPassword123!"
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse("polls:vote", args=[question.id]),
            {"choice": 99999}
        )

        self.assertEqual(response.status_code, 400)


    # Test 2: Users cannot vote on future polls
    def test_future_poll_voting(self):
        question = create_question("Future poll?", 5)

        choice = Choice.objects.create(
            question=question,
            choice_text="Yes"
        )

        user = get_user_model().objects.create_user(
            username="voter2",
            password="TestPassword123!"
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse("polls:vote", args=[question.id]),
            {"choice": choice.id}
        )

        self.assertEqual(response.status_code, 404)

        choice.refresh_from_db()
        self.assertEqual(choice.votes, 0)


    # Test 3: Empty comments are rejected
    def test_empty_comment(self):
        question = create_question("Favorite sport?", -1)

        user = get_user_model().objects.create_user(
            username="commenter1",
            password="TestPassword123!"
        )
        self.client.force_login(user)

        response = self.client.post(
            reverse("polls:add_comment", args=[question.id]),
            {"text": ""}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Comment.objects.count(), 0)


    # Test 4: Voting must use POST
    def test_vote_get_request(self):
        question = create_question("Favorite color?", -1)

        user = get_user_model().objects.create_user(
            username="voter3",
            password="TestPassword123!"
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("polls:vote", args=[question.id])
        )

        self.assertEqual(response.status_code, 405)


    # Test 5: Normal users cannot access admin
    def test_normal_user_cannot_access_admin(self):
        user = get_user_model().objects.create_user(
            username="normaluser",
            password="TestPassword123!"
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("admin:index")
        )

        self.assertNotEqual(response.status_code, 200)

class CommentManagementTests(TestCase):

    def setUp(self):
        # Create a published poll for testing.
        self.question = create_question(
            "What is your favourite programming language?",
            -1
        )

        # Create two different users to test comment ownership.
        self.user1 = get_user_model().objects.create_user(
            username="commentowner",
            password="TestPassword123!"
        )

        self.user2 = get_user_model().objects.create_user(
            username="anotheruser",
            password="TestPassword123!"
        )

        # Create a comment belonging to the first user.
        self.comment = Comment.objects.create(
            user=self.user1,
            question=self.question,
            text="Python is my favourite.",
            is_visible=True
        )

    # Test 1: A user can edit their own comment.
    def test_user_can_edit_own_comment(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse(
                "polls:edit_comment",
                args=[self.comment.id]
            ),
            {"text": "I prefer Django now."}
        )

        self.assertRedirects(
            response,
            reverse("polls:profile")
        )

        self.comment.refresh_from_db()

        self.assertEqual(
            self.comment.text,
            "I prefer Django now."
        )

    # Test 2: A user cannot edit another user's comment.
    def test_user_cannot_edit_other_users_comment(self):
        self.client.force_login(self.user2)

        response = self.client.post(
            reverse(
                "polls:edit_comment",
                args=[self.comment.id]
            ),
            {"text": "Trying to change someone else's comment."}
        )

        self.assertEqual(response.status_code, 404)

        self.comment.refresh_from_db()

        self.assertEqual(
            self.comment.text,
            "Python is my favourite."
        )

    # Test 3: An anonymous user cannot edit comments.
    def test_anonymous_user_cannot_edit_comment(self):
        response = self.client.get(
            reverse(
                "polls:edit_comment",
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 302)

    # Test 4: A user can delete their own comment.
    def test_user_can_delete_own_comment(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse(
                "polls:delete_comment",
                args=[self.comment.id]
            )
        )

        self.assertRedirects(
            response,
            reverse("polls:profile")
        )

        self.assertFalse(
            Comment.objects.filter(
                id=self.comment.id
            ).exists()
        )

    # Test 5: A user cannot delete another user's comment.
    def test_user_cannot_delete_other_users_comment(self):
        self.client.force_login(self.user2)

        response = self.client.post(
            reverse(
                "polls:delete_comment",
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Comment.objects.filter(
                id=self.comment.id
            ).exists()
        )

    # Test 6: An anonymous user cannot delete comments.
    def test_anonymous_user_cannot_delete_comment(self):
        response = self.client.post(
            reverse(
                "polls:delete_comment",
                args=[self.comment.id]
            )
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Comment.objects.filter(
                id=self.comment.id
            ).exists()
        )

    # Test 7: Visible comments appear on the public poll page.
    def test_visible_comment_appears_on_poll_page(self):
        response = self.client.get(
            reverse(
                "polls:detail",
                args=[self.question.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Python is my favourite."
        )

    # Test 8: Hidden comments do not appear on the public poll page.
    def test_hidden_comment_does_not_appear_on_poll_page(self):
        Comment.objects.create(
            user=self.user2,
            question=self.question,
            text="This comment should remain hidden.",
            is_visible=False
        )

        response = self.client.get(
            reverse(
                "polls:detail",
                args=[self.question.id]
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotContains(
            response,
            "This comment should remain hidden."
        )

    # Test 9: A logged-in user can view their profile and comments.
    def test_user_can_view_profile_and_comments(self):
        self.client.force_login(self.user1)

        response = self.client.get(
            reverse("polls:profile")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Python is my favourite."
        )

        self.assertEqual(
            response.context["total_comments"],
            1
        )


class EssentialFeatureTests(TestCase):

    def setUp(self):
        # Create a test user and log them in.
        self.user = get_user_model().objects.create_user(
            username="featureuser",
            password="TestPassword123!"
        )

        # Create a published poll for testing.
        self.question = create_question(
            "Favourite programming language?",
            -1
        )

        # Create one answer choice for the poll.
        self.choice = Choice.objects.create(
            question=self.question,
            choice_text="Python"
        )

        # Log in the test user before running the tests.
        self.client.force_login(self.user)

    # Test 1: Prevent users from voting more than once.
    def test_user_cannot_vote_twice(self):

        url = reverse(
            "polls:vote",
            args=[self.question.id]
        )

        # Submit the first vote.
        self.client.post(
            url,
            {"choice": self.choice.id}
        )

        # Try to submit a second vote on the same poll.
        response = self.client.post(
            url,
            {"choice": self.choice.id}
        )

        # Check that the second vote does not increase the vote count.
        self.assertEqual(response.status_code, 200)

        self.choice.refresh_from_db()

        self.assertEqual(self.choice.votes, 1)

        # Check that only one vote record exists for this user.
        self.assertEqual(
            Vote.objects.filter(
                user=self.user,
                question=self.question
            ).count(),
            1
        )

    # Test 2: Check that users can update their profile.
    def test_user_can_edit_profile(self):

        # Submit updated profile information.
        response = self.client.post(
            reverse("polls:edit_profile"),
            {
                "first_name": "Mohammad",
                "last_name": "Student",
                "email": "mohammad@example.com"
            }
        )

        # Check that the user is redirected to their profile.
        self.assertRedirects(
            response,
            reverse("polls:profile")
        )

        # Refresh the user information from the database.
        self.user.refresh_from_db()

        # Check that the profile information was updated.
        self.assertEqual(self.user.first_name, "Mohammad")
        self.assertEqual(self.user.last_name, "Student")
        self.assertEqual(
            self.user.email,
            "mohammad@example.com"
        )

    # Test 3: Check that users can change their password.
    def test_user_can_change_password(self):

        # Submit the old password and the new password.
        response = self.client.post(
            reverse("polls:change_password"),
            {
                "old_password": "TestPassword123!",
                "new_password1": "AnotherSecurePassword456!",
                "new_password2": "AnotherSecurePassword456!"
            }
        )

        # Check that the user is redirected to their profile.
        self.assertRedirects(
            response,
            reverse("polls:profile")
        )

        # Refresh the user information from the database.
        self.user.refresh_from_db()

        # Check that the new password is saved correctly.
        self.assertTrue(
            self.user.check_password(
                "AnotherSecurePassword456!"
            )
        )


class ProfilePictureTests(TestCase):

    # Test 1: A logged-in user can upload a profile picture.
    def test_logged_in_user_can_upload_picture(self):
        user = get_user_model().objects.create_user(
            username="pictureuser",
            password="TestPassword123!"
        )

        self.client.force_login(user)

        image_data = io.BytesIO()
        Image.new("RGB", (20, 20)).save(image_data, format="PNG")

        image = SimpleUploadedFile(
            "test.png",
            image_data.getvalue(),
            content_type="image/png"
        )

        with tempfile.TemporaryDirectory() as media_folder:
            with override_settings(MEDIA_ROOT=media_folder):
                response = self.client.post(
                    reverse("polls:upload_profile_picture"),
                    {"image": image}
                )

                self.assertRedirects(
                    response,
                    reverse("polls:profile")
                )

                profile = Profile.objects.get(user=user)

                self.assertTrue(profile.image)

                self.assertTrue(
                    profile.image.storage.exists(profile.image.name)
                )
        # Test 2: An anonymous user cannot upload a profile picture.
    def test_anonymous_user_cannot_upload_picture(self):
        response = self.client.post(
            reverse("polls:upload_profile_picture")
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            "/accounts/login/",
            response.url
        )

        self.assertEqual(Profile.objects.count(), 0)
        # Test 3: Profile pictures larger than 5 MB are rejected.
    def test_large_profile_picture_is_rejected(self):
        user = get_user_model().objects.create_user(
            username="largepictureuser",
            password="TestPassword123!"
        )

        self.client.force_login(user)

        image_data = io.BytesIO()

        # Create a valid BMP image larger than 5 MB.
        Image.new("RGB", (1600, 1200)).save(
            image_data,
            format="BMP"
        )

        image = SimpleUploadedFile(
            "large.bmp",
            image_data.getvalue(),
            content_type="image/bmp"
        )

        self.assertGreater(image.size, 5 * 1024 * 1024)

        with tempfile.TemporaryDirectory() as media_folder:
            with override_settings(MEDIA_ROOT=media_folder):
                response = self.client.post(
                    reverse("polls:upload_profile_picture"),
                    {"image": image}
                )

                self.assertRedirects(
                    response,
                    reverse("polls:profile")
                )

                profile = Profile.objects.get(user=user)

                self.assertFalse(profile.image)

class CommentReplyTests(TestCase):

    # Test 4: A reply is linked to its original comment.
    def test_reply_is_linked_to_parent_comment(self):
        user = get_user_model().objects.create_user(
            username="replyuser",
            password="TestPassword123!"
        )

        question = create_question(
            "Favourite food?",
            -1
        )

        parent_comment = Comment.objects.create(
            user=user,
            question=question,
            text="I like pizza.",
            is_visible=True
        )

        reply = Comment.objects.create(
            user=user,
            question=question,
            parent=parent_comment,
            text="I agree!",
            is_visible=True
        )

        self.assertEqual(reply.parent, parent_comment)
        self.assertEqual(reply.question, question)
        self.assertEqual(reply.user, user)

    # Test 5: Visible replies appear on the poll page.
    def test_visible_reply_appears_on_poll_page(self):
        user = get_user_model().objects.create_user(
            username="replyuser2",
            password="TestPassword123!"
        )

        question = create_question(
            "Favourite food?",
            -1
        )

        parent_comment = Comment.objects.create(
            user=user,
            question=question,
            text="I like pizza.",
            is_visible=True
        )

        Comment.objects.create(
            user=user,
            question=question,
            parent=parent_comment,
            text="I agree with this comment!",
            is_visible=True
        )

        response = self.client.get(
            reverse("polls:detail", args=[question.id])
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "I agree with this comment!"
        )
        # Test 6: Hidden replies do not appear on the poll page.
    def test_hidden_reply_does_not_appear_on_poll_page(self):
        user = get_user_model().objects.create_user(
            username="replyuser3",
            password="TestPassword123!"
        )

        question = create_question(
            "Favourite food?",
            -1
        )

        parent_comment = Comment.objects.create(
            user=user,
            question=question,
            text="I like pizza.",
            is_visible=True
        )

        Comment.objects.create(
            user=user,
            question=question,
            parent=parent_comment,
            text="This reply should be hidden.",
            is_visible=False
        )

        response = self.client.get(
            reverse("polls:detail", args=[question.id])
        )

        self.assertEqual(response.status_code, 200)

        self.assertNotContains(
            response,
            "This reply should be hidden."
        )