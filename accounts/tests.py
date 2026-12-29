from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Follow, Profile


class RegistrationTests(TestCase):
    def test_registration_creates_user_and_profile(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password1': 'SafePassword123!',
                'password2': 'SafePassword123!',
            },
        )

        self.assertRedirects(response, reverse('home'))
        self.assertTrue(Profile.objects.filter(user__username='newuser').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_registration_rejects_weak_password(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'newuser',
                'email': 'newuser@example.com',
                'password1': 'password',
                'password2': 'password',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())
        self.assertContains(response, 'too common')

    def test_registration_page_renders(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'register.html')

    def test_profile_page_displays_signed_in_users_profile(self):
        user = User.objects.create_user(
            username='profileuser',
            password='SafePassword123!',
        )
        profile = Profile.objects.create(
            user=user,
            bio='Hello there',
        )
        self.client.force_login(profile.user)

        response = self.client.get(reverse('profile'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'profile.html')
        self.assertContains(response, 'Hello there')

    def test_profile_page_requires_authentication(self):
        response = self.client.get(reverse('profile'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('profile')}")

    def test_login_and_logout(self):
        User.objects.create_user(username='returning', password='SafePassword123!')

        login_response = self.client.post(
            reverse('login'),
            {'username': 'returning', 'password': 'SafePassword123!'},
        )

        self.assertRedirects(login_response, reverse('home'))
        self.assertIn('_auth_user_id', self.client.session)

        logout_response = self.client.post(reverse('logout'))

        self.assertRedirects(logout_response, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_page_renders(self):
        response = self.client.get(reverse('login'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_follow_can_be_added_and_removed(self):
        self.user = User.objects.create_user(
            username='follower',
            password='SafePassword123!',
        )
        self.client.force_login(self.user)
        other_user = User.objects.create_user(
            username='otheruser',
            password='SafePassword123!',
        )
        url = reverse('toggle_follow', args=[other_user.pk])

        add_response = self.client.post(url)
        self.assertRedirects(
            add_response,
            reverse('user_profile', args=[other_user.pk]),
        )
        self.assertTrue(
            Follow.objects.filter(follower=self.user, following=other_user).exists(),
        )

        self.client.post(url)
        self.assertFalse(
            Follow.objects.filter(follower=self.user, following=other_user).exists(),
        )

    def test_user_cannot_follow_themselves(self):
        self.user = User.objects.create_user(
            username='selfuser',
            password='SafePassword123!',
        )
        self.client.force_login(self.user)
        self.client.post(reverse('toggle_follow', args=[self.user.pk]))

        self.assertFalse(
            Follow.objects.filter(follower=self.user, following=self.user).exists(),
        )

    def test_edit_profile_saves_bio_and_profile_picture_url(self):
        user = User.objects.create_user(
            username='edituser',
            password='SafePassword123!',
        )
        profile = Profile.objects.create(user=user)
        self.client.force_login(user)

        response = self.client.post(
            reverse('edit_profile'),
            {
                'bio': 'Learning Django',
                'profile_pic': 'https://example.com/avatar.png',
            },
        )

        self.assertRedirects(response, reverse('profile'))
        profile.refresh_from_db()
        self.assertEqual(profile.bio, 'Learning Django')
        self.assertEqual(profile.profile_pic, 'https://example.com/avatar.png')
