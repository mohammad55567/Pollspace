
from django import forms
from django.contrib.auth import get_user_model

from .models import Comment, Profile

User = get_user_model()


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]

        widgets = {
            "text": forms.Textarea(attrs={
                "placeholder": "Write your comment...",
                "rows": 4,
            })
        }


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

        widgets = {
            "first_name": forms.TextInput(attrs={
                "placeholder": "Enter your first name"
            }),
            "last_name": forms.TextInput(attrs={
                "placeholder": "Enter your last name"
            }),
            "email": forms.EmailInput(attrs={
                "placeholder": "Enter your email address"
            }),
        }


class ProfilePictureForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["image"]

        widgets = {
            "image": forms.ClearableFileInput(attrs={
                "accept": "image/*"
            })
        }

    # Check the image size before saving it.
    def clean_image(self):
        image = self.cleaned_data.get("image")

        # Limit profile pictures to 5 MB.
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Image must be smaller than 5 MB."
            )

        return image
