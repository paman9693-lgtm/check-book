from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('title', 'category', 'excerpt', 'content', 'status', 'featured', 'read_time')
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'A memorable title'}),
            'excerpt': forms.Textarea(attrs={'rows': 3, 'placeholder': 'A short summary'}),
            'content': forms.Textarea(attrs={'rows': 16, 'placeholder': 'Start writing...'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('name', 'body')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Your name'}),
            'body': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share your thoughts...'}),
        }
