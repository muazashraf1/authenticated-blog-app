from django.shortcuts import render, redirect, get_object_or_404
from .models import CustomUser, Blog
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import BlogForm
from django.contrib import messages

# ====== AUTHENTICATION VIEWS ======

def home_view(request):
    """
    Home view - redirects to blog list page
    """
    return redirect("blog_list")


def register_view(request):
    """
    User registration view - allows new users to create account
    """
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if CustomUser.objects.filter(email=email).exists():
            return render(request, 'register.html', {"error": "Email already exists!"})
        
        user = CustomUser.objects.create(
            email=email,
            full_name=full_name
        )

        user.set_password(password)
        user.save()

        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, "register.html")


def login_view(request):
    """
    User login view - authenticates user credentials
    """
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        if not email or not password:
            return render(request, "login.html", {"error": "All fields are required!"})

        user = authenticate(request, email=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.full_name}!")
            return redirect("blog_list")
        else:
            return render(request, "login.html", {
                "error": "Invalid email or password!"
            })
    return render(request, "login.html")


@login_required(login_url="login")
def logout_view(request):
    """
    User logout view - logs out authenticated user
    Only accessible to logged-in users
    """
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out successfully!")
        return redirect("login")

    return redirect("blog_list")


# ====== BLOG VIEWS ======

def blog_list_view(request):
    """
    Blog list view - displays all published blogs
    Accessible to everyone (logged-in users and guests)
    """
    blogs = Blog.objects.filter(status="published").order_by('-created_at')

    context = {
        "blogs": blogs,
        "total_blogs": blogs.count()
    }

    return render(request, "blogs/blog_list.html", context)


def blog_detail_view(request, slug):
    """
    Blog detail view - displays full blog content
    - Published blogs: visible to everyone
    - Draft blogs: only visible to the author
    """
    blog = get_object_or_404(Blog, slug=slug)

    # Check if draft blog belongs to current user
    if blog.status == "draft" and blog.author != request.user:
        messages.error(request, "You don't have permission to view this blog!")
        return redirect("blog_list")

    context = {
        "blog": blog,
        "is_author": request.user == blog.author if request.user.is_authenticated else False
    }

    return render(request, "blogs/blog_detail.html", context)


@login_required(login_url="login")
def create_blog_view(request):
    """
    Create blog view - allows logged-in users to create new blog posts
    Only accessible to logged-in users
    """
    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            blog = form.save(commit=False)
            blog.author = request.user
            blog.save()
            messages.success(request, "Blog created successfully!")
            return redirect("blog_detail", slug=blog.slug)
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = BlogForm()

    context = {
        "form": form,
        "action": "Create"
    }

    return render(request, "blogs/create_blog.html", context)


@login_required(login_url="login")
def edit_blog_view(request, slug):
    """
    Edit blog view - allows only the author to edit their own blog posts
    Only the blog author can access this view
    """
    blog = get_object_or_404(Blog, slug=slug)

    # Check if user is the author
    if blog.author != request.user:
        messages.error(request, "You can only edit your own blogs!")
        return redirect("blog_detail", slug=slug)

    if request.method == "POST":
        form = BlogForm(request.POST, request.FILES, instance=blog)
        if form.is_valid():
            form.save()
            messages.success(request, "Blog updated successfully!")
            return redirect("blog_detail", slug=blog.slug)
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = BlogForm(instance=blog)

    context = {
        "form": form,
        "blog": blog,
        "action": "Edit"
    }

    return render(request, "blogs/edit_blog.html", context)


@login_required(login_url="login")
def delete_blog_view(request, slug):
    """
    Delete blog view - allows only the author to delete their own blog posts
    Requires POST request for confirmation
    Only the blog author can access this view
    """
    blog = get_object_or_404(Blog, slug=slug)

    # Check if user is the author
    if blog.author != request.user:
        messages.error(request, "You can only delete your own blogs!")
        return redirect("blog_detail", slug=slug)

    if request.method == "POST":
        blog_title = blog.title
        blog.delete()
        messages.success(request, f"Blog '{blog_title}' deleted successfully!")
        return redirect("blog_list")

    context = {
        "blog": blog
    }

    return render(request, "blogs/delete_blog.html", context)


@login_required(login_url="login")
def profile_view(request):
    """
    User profile view - displays user details and their blogs
    Only accessible to logged-in users (shows own profile)
    """
    blogs = Blog.objects.filter(author=request.user).order_by('-created_at')
    
    total_blogs = blogs.count()
    published_blogs = blogs.filter(status="published").count()
    draft_blogs = blogs.filter(status="draft").count()

    context = {
        "user_profile": request.user,
        "blogs": blogs,
        "total_blogs": total_blogs,
        "published_blogs": published_blogs,
        "draft_blogs": draft_blogs
    }

    return render(request, "blogs/profile.html", context)
