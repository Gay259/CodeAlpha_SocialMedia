from django.contrib.auth.decorators import login_required
from django.db.models import Count, Exists, OuterRef
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import CommentForm, PostForm
from .models import Comment, Post, PostLike


def feed(request):
    posts = Post.objects.select_related('author').prefetch_related(
        'comments__author',
    ).annotate(
        like_count=Count('likes'),
    )
    if request.user.is_authenticated:
        posts = posts.annotate(
            user_liked=Exists(
                PostLike.objects.filter(post_id=OuterRef('pk'), user=request.user),
            ),
        )
    return render(request, 'home.html', {
        'posts': posts,
        'comment_form': CommentForm(),
    })


@login_required
def create_post(request):
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('home')
    else:
        form = PostForm()

    return render(request, 'posts/create_post.html', {'form': form})


@login_required
@require_POST
def toggle_like(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    like, created = PostLike.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    return redirect('home')


@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
    else:
        messages.error(request, 'Enter a comment of 1 to 500 characters.')
    return redirect('home')
