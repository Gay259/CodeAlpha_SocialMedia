from django import forms
from .models import Comment, Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content']
        labels = {'content': 'What would you like to share?'}
        widgets = {
            'content': forms.Textarea({
                'rows': 4,
                'data-character-count': '#post-character-count',
            }),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['content']
        widgets = {
            'content': forms.Textarea({
                'rows': 2,
                'maxlength': 500,
            }),
        }
