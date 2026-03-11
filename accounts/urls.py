from django.urls import path
from django.contrib import admin
from .views import *

urlpatterns = [
    path("", home_view, name="home"),
    path("register/", register_view, name="register"),
    path("login/", login_view, name="login"),
    # path("dashboard/", dashboard_view, name="dashboard"),
    path("logout/", logout_view, name="logout"),
    path("blogs/", blog_list_view, name="blog_list"),
    path("blogs/<slug:slug>/", blog_detail_view, name="blog_detail"),
    path("blog/create/", create_blog_view, name="create_blog"),
    path("blog/<slug:slug>/edit/", edit_blog_view, name="edit_blog"),
    path("blog/<slug:slug>/delete/", delete_blog_view, name="delete_blog"),
    path("profile/", profile_view, name="profile"),
]
