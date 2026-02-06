from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.http import require_http_methods
from .models import Item, Comment
from .forms import ItemForm, CommentForm, SignUpForm, LoginForm

def home(request):
    items = Item.objects.all()
    return render(request, 'home/home.html', {'items': items})

def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    comments = item.comments.all()
    comment_form = CommentForm()
    
    if request.method == 'POST' and 'comment_submit' in request.POST:
        if not request.user.is_authenticated:
            messages.warning(request, 'You must be logged in to comment.')
            return redirect('login')
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.item = item
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added successfully!')
            return redirect('item_detail', pk=item.pk)
    
    return render(request, 'home/item_detail.html', {
        'item': item,
        'comments': comments,
        'comment_form': comment_form
    })

@login_required
def item_create(request):
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.author = request.user
            item.save()
            messages.success(request, 'Item created successfully!')
            return redirect('home')
    else:
        form = ItemForm()
    return render(request, 'home/item_form.html', {'form': form, 'title': 'Create New Item'})

def item_update(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, 'Item updated successfully!')
            return redirect('item_detail', pk=item.pk)
    else:
        form = ItemForm(instance=item)
    return render(request, 'home/item_form.html', {'form': form, 'title': 'Edit Item', 'item': item})

def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if request.method == 'POST':
        item.delete()
        messages.success(request, 'Item deleted successfully!')
        return redirect('home')
    return render(request, 'home/item_confirm_delete.html', {'item': item})

@login_required
@require_http_methods(["POST"])
def upvote(request, pk):
    item = get_object_or_404(Item, pk=pk)
    item.upvotes += 1
    item.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'upvotes': item.upvotes, 'downvotes': item.downvotes, 'score': item.score})
    return redirect('home')

@login_required
@require_http_methods(["POST"])
def downvote(request, pk):
    item = get_object_or_404(Item, pk=pk)
    item.downvotes += 1
    item.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'upvotes': item.upvotes, 'downvotes': item.downvotes, 'score': item.score})
    return redirect('home')

def comment_update(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    item = comment.item
    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Comment updated successfully!')
            return redirect('item_detail', pk=item.pk)
    else:
        form = CommentForm(instance=comment)
    return render(request, 'home/comment_form.html', {
        'form': form,
        'comment': comment,
        'item': item,
        'title': 'Edit Comment'
    })

def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    item = comment.item
    if request.method == 'POST':
        comment.delete()
        messages.success(request, 'Comment deleted successfully!')
        return redirect('item_detail', pk=item.pk)
    return render(request, 'home/comment_confirm_delete.html', {
        'comment': comment,
        'item': item
    })

@login_required
@require_http_methods(["POST"])
def comment_upvote(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    comment.upvotes += 1
    comment.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'upvotes': comment.upvotes,
            'downvotes': comment.downvotes,
            'score': comment.score
        })
    return redirect('item_detail', pk=comment.item.pk)

@login_required
@require_http_methods(["POST"])
def comment_downvote(request, pk):
    comment = get_object_or_404(Comment, pk=pk)
    comment.downvotes += 1
    comment.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'upvotes': comment.upvotes,
            'downvotes': comment.downvotes,
            'score': comment.score
        })
    return redirect('item_detail', pk=comment.item.pk)

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}! Your account has been created successfully.')
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'home/signup.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            # Get next URL from POST or GET
            next_url = request.POST.get('next') or request.GET.get('next', 'home')
            # Handle URL names vs full URLs
            if next_url.startswith('/'):
                return redirect(next_url)
            return redirect(next_url)
    else:
        form = LoginForm()
    next_param = request.GET.get('next', '')
    return render(request, 'home/login.html', {'form': form, 'next': next_param})

def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def profile_view(request, username=None):
    if username:
        profile_user = get_object_or_404(User, username=username)
    else:
        profile_user = request.user
    
    user_items = Item.objects.filter(author=profile_user).order_by('-created_at')
    user_comments = Comment.objects.filter(author=profile_user).order_by('-created_at')
    
    # Calculate stats
    total_posts = user_items.count()
    total_comments = user_comments.count()
    total_karma = sum(item.score for item in user_items) + sum(comment.score for comment in user_comments)
    
    return render(request, 'home/profile.html', {
        'profile_user': profile_user,
        'user_items': user_items[:10],  # Show latest 10 posts
        'user_comments': user_comments[:10],  # Show latest 10 comments
        'total_posts': total_posts,
        'total_comments': total_comments,
        'total_karma': total_karma,
        'is_own_profile': request.user == profile_user
    })
