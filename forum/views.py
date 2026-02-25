from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.core.paginator import Paginator
from .models import Category, Topic, Comment
from .forms import TopicForm, CommentForm

def home(request):
    categories = Category.objects.filter(parent__isnull=True)
    return render(request, 'forum/home.html', {'categories': categories})

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    subcategories = category.children.all()
    topics = Topic.objects.filter(category=category).select_related('author').annotate(comments_count=Count('comments'))
    paginator = Paginator(topics, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'forum/category_detail.html', {'category': category, 'subcategories': subcategories, 'page_obj': page_obj})

def topic_detail(request, topic_id):
    topic = get_object_or_404(Topic.objects.select_related('author'), id=topic_id)
    topic.views += 1
    topic.save(update_fields=['views'])
    comments = topic.comments.select_related('author').all()
    paginator = Paginator(comments, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.topic = topic
            comment.author = request.user
            comment.save()
            messages.success(request, 'Комментарий добавлен!')
            return redirect('forum:topic_detail', topic_id=topic.id)
    else:
        form = CommentForm()
    
    return render(request, 'forum/topic_detail.html', {'topic': topic, 'page_obj': page_obj, 'form': form})

@login_required
def create_topic(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    if request.method == 'POST':
        form = TopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.category = category
            topic.author = request.user
            topic.save()
            messages.success(request, 'Тема успешно создана!')
            return redirect('forum:topic_detail', topic_id=topic.id)
    else:
        form = TopicForm()
    return render(request, 'forum/create_topic.html', {'form': form, 'category': category})

@login_required
def delete_topic(request, topic_id):
    topic = get_object_or_404(Topic, id=topic_id)
    if request.user == topic.author or request.user.is_staff or request.user.groups.filter(name='Модераторы').exists():
        category_slug = topic.category.slug
        topic.delete()
        messages.success(request, 'Тема удалена!')
        return redirect('forum:category_detail', slug=category_slug)
    else:
        messages.error(request, 'У вас нет прав для удаления этой темы!')
        return redirect('forum:topic_detail', topic_id=topic.id)

@login_required
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    topic_id = comment.topic.id
    if request.user == comment.author or request.user.is_staff or request.user.groups.filter(name='Модераторы').exists():
        comment.delete()
        messages.success(request, 'Комментарий удален!')
    else:
        messages.error(request, 'У вас нет прав для удаления этого комментария!')
    return redirect('forum:topic_detail', topic_id=topic_id)