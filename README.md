# PollSpace – Django Polling Website

## 1. Project Overview

PollSpace is a polling website developed using Python and Django.

The website allows users to register, log in, vote on polls, view results, write comments, reply to comments and manage their profiles.

Users can also upload profile pictures, edit and delete their own comments, and update their account information.

Administrators can manage polls, comments and users using the customised Django admin panel. The admin panel also includes a dashboard for website statistics and a dedicated page for poll results.

****Developed by:**** Mohammad Alabd Alfattah

## 2. Main Features

- ****User Registration:**** New users can create an account.

- ****Login and Logout:**** Registered users can log in and log out.

- ****Poll Voting:**** Logged-in users can select an answer and vote.

- ****One Vote Per Poll:**** Users can only vote once on each poll.

- ****Poll Results:**** Users can view vote totals and percentages.

- ****Poll Search:**** Users can search for polls.

- ****Poll Sorting:**** Users can sort polls by newest, oldest or most popular.

- ****Comments:**** Logged-in users can write comments on polls.

- ****Comment Replies:**** Logged-in users can reply to comments.

- ****Edit Comments:**** Users can edit their own comments.

- ****Delete Comments:**** Users can delete their own comments.

- ****Comment Moderation:**** Administrators can manage comment visibility.

- ****User Profile:**** Users can view their voting history and comments.

- ****Profile Pictures:**** Users can upload, change and remove their profile pictures.

- ****Comment Profile Pictures:**** Users' profile pictures appear beside their comments and replies.

- ****Edit Profile:**** Users can update their personal information.

- ****Change Password:**** Users can change their account password.

- ****Admin Panel:**** Administrators can manage polls, comments and users.

- ****Admin Dashboard:**** Displays website statistics.

- ****Admin Poll Results:**** Administrators can view detailed voting results on a dedicated admin page.

- ****Responsive Design:**** CSS supports different screen sizes.

- ****Comment Reactions:**** Users can react with Like, Love, Laugh, Wow, Sad, Angry or Dislike.

- ****Reaction Details:**** Users can click reaction counts to view usernames.

- ****Confirmation Popups:**** Users can confirm or cancel comment deletion and profile picture removal.

- ****Feedback Messages:**** Profile picture actions display success or error messages.

## 3. Technologies Used

- Python

- Django

- HTML

- CSS

- JavaScript

- SQLite

- Django Template Language

- Pillow (image upload support)

## 4. Project Structure

```text
django.coursewrok-mohammad/
│
├── media/
│   └── profile_pictures/
│
├── mysite/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── polls/
│   ├── migrations/
│   │
│   ├── static/
│   │   └── polls/
│   │       └── style.css
│   │
│   ├── templates/
│   │   ├── admin/
│   │   │   └── polls/
│   │   │       └── question/
│   │   │           └── results.html
│   │   │
│   │   └── polls/
│   │       ├── change_password.html
│   │       ├── detail.html
│   │       ├── edit_comment.html
│   │       ├── edit_profile.html
│   │       ├── index.html
│   │       ├── profile.html
│   │       └── results.html
│   │
│   ├── templatetags/
│   │   ├── __init__.py
│   │   └── admin_stats.py
│   │
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── Screenshots/
│
├── templates/
│   ├── admin/
│   │   ├── auth/
│   │   │   └── user/
│   │   │       └── change_list.html
│   │   │
│   │   ├── polls/
│   │   │   ├── comment/
│   │   │   │   └── change_list.html
│   │   │   └── question/
│   │   │       └── change_list.html
│   │   │
│   │   ├── login.html
│   │   ├── base_site.html
│   │   └── index.html
│   │
│   ├── registration/
│   │   ├── login.html
│   │   └── register.html
│   │
│   └── base.html
│
├── .gitignore
├── db.sqlite3
├── manage.py
├── README.md
└── requirements.txt
```

The `migrations/` folder contains the database migration files used by Django to create and update the database.

The local database (`db.sqlite3`) and uploaded media are excluded from GitHub. Django creates the database when migrations are applied. Use the admin panel to create sample polls if starting with an empty database.

## 5. Installation and Setup

### Step 1 – Install Python

Make sure Python is installed on your computer and is compatible with the Django version in `requirements.txt`. Open a terminal in the project folder containing `manage.py`.

Depending on your system, use `python` or `python3`. If `python` is not recognised, use `python3` instead. Run only one of the alternatives shown for each command.

### Step 2 – Create a Virtual Environment

```bash
python3 -m venv .venv
```

Or:

```bash
python -m venv .venv
```

### Step 3 – Activate the Virtual Environment

On macOS or Linux:

```bash
source .venv/bin/activate
```

On Windows:

```text
.\.venv\Scripts\Activate.ps1
```

### Step 4 – Install Dependencies

```bash
python -m pip install -r requirements.txt
```

Or:

```bash
python3 -m pip install -r requirements.txt
```

Pillow is required for profile picture uploads and must be included in `requirements.txt`.

### Step 5 – Configure the Secret Key

The Django secret key is stored in an environment variable for security and is not included in the GitHub repository.

On Windows (PowerShell):

```powershell
$env:DJANGO_SECRET_KEY = python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

On macOS or Linux:

```bash
export DJANGO_SECRET_KEY=$(python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
```

Use `python3` instead of `python`, or vice versa, if required by your system. Run the remaining setup commands in the same terminal. Set the variable again in a new terminal if it is not already configured.

### Step 6 – Apply Database Migrations

```bash
python manage.py migrate
```

Or:

```bash
python3 manage.py migrate
```

### Step 7 – Create an Administrator Account

```bash
python manage.py createsuperuser
```

Or:

```bash
python3 manage.py createsuperuser
```

### Step 8 – Start the Server

```bash
python manage.py runserver
```

Or:

```bash
python3 manage.py runserver
```

Open the website:

http://127.0.0.1:8000/polls/

Admin panel:

http://127.0.0.1:8000/admin/

## 6. How the Website Works

### Registration and Login

New users can register using the registration page.

Registered users can log in using their username and password.

Django's authentication system manages user accounts and passwords.

### Polls and Voting

The homepage displays available polls.

Users can search for polls and sort them by newest, oldest or most popular.

Users can open a poll and view its available choices.

Only logged-in users can submit a vote.

Each user can vote only once on each poll.

After voting, users can view the poll results.

### Poll Results

The results page displays the number of votes for each choice.

It also calculates the percentage of votes for each choice.

### Comments and Replies

Logged-in users can submit comments on polls.

Each comment displays the username, profile picture, comment text and date.

Users can reply to other users' comments.

Replies are displayed underneath the original comment.

Users can edit or delete their own comments.

Administrators can manage comments and their visibility.

If a user has not uploaded a profile picture, the first letter of their username is displayed instead.

### Comment Reactions

Users can select a reaction on a comment or reply. Reaction counts are displayed and clicking a count opens a list of usernames. JavaScript retrieves reaction details from a Django JSON endpoint.

### User Profiles

Users can access their profile page.

The profile displays:

- Username and account information.

- Profile picture.

- Total votes.

- Total comments.

- Voting history.

- Previous comments.

Users can upload, change or remove their profile picture.

Removing a profile picture requires confirmation. Django messages provide feedback after successful or invalid profile picture submissions.

Profile pictures are stored in the `media/profile_pictures/` folder.

Users can also edit their profile information and change their password.

### Administration

Administrators can use the Django admin panel to manage users, polls and comments.

The customised admin dashboard displays website statistics.

Administrators can also open a dedicated poll results page to view the total votes and percentage for each answer.

## 7. Database Models

****Question:**** Stores the poll question and publication date.

****Choice:**** Stores the possible answers and vote counts.

****Comment:**** Stores the comment text, user, related question, visibility status, creation date and optional parent comment for replies.

****Vote:**** Records which user has voted on a poll. A database constraint prevents duplicate votes by the same user on the same poll.

****Profile:**** Stores the user's uploaded profile picture and links it to their account.

****CommentReaction:**** Stores a user, comment and selected reaction. A database uniqueness constraint prevents multiple reaction records for the same user and comment.

****User:**** Django's built-in User model manages accounts and authentication.

## 8. Validation and Security

PollSpace includes several validation and security features:

- Only authenticated users can vote and comment.

- Voting and comment submission require POST requests.

- Django CSRF protection is used in forms.

- Invalid voting choices are rejected.

- Users cannot vote more than once on the same poll.

- Empty comments are rejected.

- Users can only edit and delete their own comments.

- Only logged-in users can upload or change their profile pictures.

- Profile picture uploads have a 5 MB size limit.

- Django's image field validates uploaded images.

- Future polls cannot be accessed through the public poll detail page.

- Django admin access is restricted to authorised staff users.

- Django's authentication system securely hashes passwords.

- The Django secret key is stored in an environment variable.
- The `.gitignore` file excludes the local database, uploaded media, virtual environments, Python cache files and environment files from Git tracking.

## 9. Testing

The application uses Django's built-in testing framework.

Automated tests cover application functionality, including:

- Question publication dates.

- Homepage poll filtering.

- Poll detail pages.

- User registration.

- Login requirements for voting.

- Successful voting.

- Comment submission.

- Invalid voting choices.

- Voting on future polls.

- Empty comment validation.

- POST-only voting.

- Admin access permissions.

- Profile picture uploads.

- Profile picture upload login protection.

- Profile picture size validation (5 MB).

- Comment reply relationships.

- Visible and hidden comment replies.

To run the tests:

```bash
python manage.py test polls
```

Or:

```bash
python3 manage.py test polls
```

### Automated Test Results

The latest test run executed 39 automated tests successfully.

****Total tests:**** 39

****Passed:**** 39

****Failed:**** 0

The terminal reported:

```text
Found 39 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.......................................
----------------------------------------------------------------------
Ran 39 tests in 11.097s
OK
Destroying test database for alias 'default'...
```

All 39 automated tests passed on 25 November 2026. The existing suite has not been expanded to verify every new reaction or popup feature. The new tests include profile picture uploads, the 5 MB upload limit, login protection, and visible and hidden comment replies. These results confirm the functionality covered by the tests, not every feature of the website.

### Manual Testing Results

| Test | Expected Result | Actual Result | Status |
|---|---|---|---|
| User registration | New account can be created | Registration successful | PASS |
| User login | Registered user can log in | Login successful | PASS |
| Create poll | Admin can create a poll | Poll created successfully | PASS |
| Edit poll | Admin can update a question | Question updated successfully | PASS |
| Delete poll | Admin can delete a question | Question deleted successfully | PASS |
| Search polls | Search returns matching questions | Correct question displayed | PASS |
| User voting | Logged-in user can vote | Vote recorded successfully | PASS |
| Duplicate voting | User cannot vote twice | Second vote rejected | PASS |
| Comment submission | User can post a comment | Comment displayed successfully | PASS |
| Edit comment | User can edit their own comment | Comment updated successfully | PASS |
| Delete comment | User can delete their own comment | Comment deleted successfully | PASS |
| Admin permissions | Normal user cannot access admin panel | Access denied | PASS |
| Reaction selection | Correct reaction count is displayed | Reaction counts updated correctly | PASS |
| Reaction usernames | Clicking a count displays usernames | Usernames displayed correctly | PASS |
| Comment deletion confirmation | Cancel preserves comment; confirm deletes it | Both actions worked correctly | PASS |
| Profile photo removal confirmation | Cancel preserves photo; confirm removes it | Both actions worked correctly | PASS |
| Photo feedback | Valid upload or removal displays success; invalid upload displays error | Success and error messages displayed correctly | PASS |

****Manual tests:**** 17 passed, 0 failed.

Manual testing was carried out using the website and Django admin panel.

Profile picture upload and removal were also tested. Image replacement and comment avatar display can be checked separately.

Screenshots were captured to demonstrate the main features, including voting, comments, profile management and administration.

## 10. Debugging

During development, Django system checks and automated tests were used to identify problems.

The following improvements were made:

- Removed misplaced test methods from the models.

- Removed duplicate imports and unnecessary code.

- Added validation for invalid voting choices.

- Restricted voting to POST requests.

- Prevented voting on future polls.

- Improved comment form validation.

- Added comment editing and deletion.

- Added comment replies.

- Added user profile management.

- Added profile picture uploads.

- Displayed profile pictures beside comments and replies.

- Added a dedicated Admin results page.

- Added security and validation tests.

- Corrected the admin template folder structure.

- Fixed an issue with Django admin model registration.

- Improved profile picture styling.

- Fixed a missing closing Django template block on the profile page.

- Added confirmation dialogs and corrected premature form submission.

- Improved reaction username popup behaviour.

The following command was used to check the project:

```bash
python manage.py check
```

Or:

```bash
python3 manage.py check
```

The system check on 25 November 2026 reported no issues (0 silenced).

## 11. Future Improvements

Possible future improvements include:

- Adding password reset through email.

- Adding pagination for polls and comments.

- Improving poll filtering options.

- Adding more detailed statistics to the admin dashboard.

- Improving accessibility and mobile responsiveness.

- Adding automated tests for the custom admin poll results page.

- Adding more tests for profile picture replacement and removal.

- Adding automated tests for reactions and browser-based confirmation dialogs.

---

**Developed by Mohammad Alabd Alfattah**

**PollSpace – Django Polling Website**
