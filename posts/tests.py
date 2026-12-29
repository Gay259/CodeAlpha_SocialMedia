from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Comment, Post, PostLike


class PostTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='postuser',
            password='SafePassword123!',
        )
        self.client.force_login(self.user)

    def test_create_post_assigns_signed_in_author(self):
        response = self.client.post(
            reverse('create_post'),
            {'content': 'My first post'},
        )

        self.assertRedirects(response, reverse('home'))
        post = Post.objects.get()
        self.assertEqual(post.author, self.user)
        self.assertEqual(post.content, 'My first post')

    def test_feed_displays_posts(self):
        Post.objects.create(author=self.user, content='Visible in the feed')

        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')
        self.assertContains(response, 'Visible in the feed')
        self.assertContains(response, self.user.username)

    def test_creating_post_requires_authentication(self):
        self.client.logout()

        response = self.client.get(reverse('create_post'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('create_post')}",
        )

    def test_like_can_be_added_and_removed(self):
        post = Post.objects.create(author=self.user, content='Like this post')
        url = reverse('toggle_like', args=[post.pk])

        add_response = self.client.post(url)
        self.assertRedirects(add_response, reverse('home'))
        self.assertTrue(PostLike.objects.filter(post=post, user=self.user).exists())

        remove_response = self.client.post(url)
        self.assertRedirects(remove_response, reverse('home'))
        self.assertFalse(PostLike.objects.filter(post=post, user=self.user).exists())

    def test_like_requires_authentication(self):
        post = Post.objects.create(author=self.user, content='Protected like')
        self.client.logout()

        response = self.client.post(reverse('toggle_like', args=[post.pk]))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('toggle_like', args=[post.pk])}",
        )

    def test_comment_is_saved_with_post_and_signed_in_author(self):
        post = Post.objects.create(author=self.user, content='Post to comment on')

        response = self.client.post(
            reverse('add_comment', args=[post.pk]),
            {'content': 'This is a comment'},
        )

        self.assertRedirects(response, reverse('home'))
        comment = Comment.objects.get()
        self.assertEqual(comment.post, post)
        self.assertEqual(comment.author, self.user)
        self.assertEqual(comment.content, 'This is a comment')

    def test_empty_comment_is_not_saved(self):
        post = Post.objects.create(author=self.user, content='Post for empty comment')

        response = self.client.post(
            reverse('add_comment', args=[post.pk]),
            {'content': ''},
        )

        self.assertRedirects(response, reverse('home'))
        self.assertFalse(Comment.objects.exists())

    def test_comment_requires_authentication(self):
        post = Post.objects.create(author=self.user, content='Protected comment')
        self.client.logout()

        response = self.client.post(
            reverse('add_comment', args=[post.pk]),
            {'content': 'Anonymous comment'},
        )

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('add_comment', args=[post.pk])}",
        )
