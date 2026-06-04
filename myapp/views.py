from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import get_user_model, login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Post, Category, Tag, Comment, Like, Follow
from .forms import PostForm, CommentForm
from .models import *
from django.core.mail import send_mail
from django.conf import settings
import random



User = get_user_model()
# Views
def home(request):
    """Landing page for WriteSphere."""
    featured_posts = Post.objects.filter(is_published=True).order_by('-likes')[:3]
    return render(request, 'home.html', {'featured_posts': featured_posts})

def index(request):
    posts = Post.objects.filter(is_published=True).order_by('-created_at')[:5]
    # Get top 5 authors based on post count
    authors = User.objects.all()[:5] 
    
    query = request.GET.get('q')
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query) |
            Q(author__first_name__icontains=query)
        )
        
    category_slug = request.GET.get('category')
    if category_slug:
        posts = posts.filter(category__slug=category_slug)

    return render(request, 'index.html', {
        'posts': posts,
        'authors': authors
    })

def explore(request):
    posts = Post.objects.filter(is_published=True).order_by('-created_at')
    
    query = request.GET.get('q')
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query)
        )
        
    category_slug = request.GET.get('category')
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
        
    return render(request, 'explore.html', {
        'posts': posts,
    })

def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug)
    liked = False
    if request.user.is_authenticated:
        liked = Like.objects.filter(post=post, user=request.user).exists()
    
    comment_form = CommentForm()
    related_posts = Post.objects.filter(category=post.category).exclude(id=post.id)[:3]
    return render(request, 'post_detail.html', {
        'post': post,
        'liked': liked,
        'comment_form': comment_form,
        'related_posts': related_posts
    })

def random_post(request):
    post = Post.objects.order_by('?').first()
    if post:
        return redirect('post_detail', slug=post.slug)
    return redirect('index')

@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m() # For tags
            messages.success(request, "Story published successfully!")
            return redirect('post_detail', slug=post.slug)
    else:
        form = PostForm()
    return render(request, 'post_form.html', {'form': form})

@login_required
def post_edit(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Story updated successfully!")
            return redirect('post_detail', slug=post.slug)
    else:
        form = PostForm(instance=post)
    return render(request, 'post_form.html', {'form': form})

@login_required
def post_delete(request, slug):
    post = get_object_or_404(Post, slug=slug, author=request.user)
    post.delete()
    messages.success(request, "Story deleted successfully.")
    return redirect('index')

@login_required
def post_like(request, slug):
    post = get_object_or_404(Post, slug=slug)
    like_qs = Like.objects.filter(post=post, user=request.user)
    if like_qs.exists():
        like_qs.delete()
    else:
        Like.objects.create(post=post, user=request.user)
    return redirect('post_detail', slug=slug)

@login_required
def add_comment(request, slug):
    post = get_object_or_404(Post, slug=slug)
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.user = request.user
            comment.save()
            messages.success(request, "Comment added!")
    return redirect('post_detail', slug=slug)

# Authentication Views
def register(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        mobile = request.POST.get('mno')
        password = request.POST.get('password')
        cpassword = request.POST.get('cpassword')

        if User.objects.filter(email=email).exists():
            messages.error(request, "User with this email already exists!")
            return render(request, 'register.html')

        if password != cpassword:
            messages.error(request, "Passwords do not match!")
            return render(request, 'register.html')

        user = User.objects.create_user(
            username=email, 
            email=email,
            password=password,
            first_name=name,
            mobile=mobile
        )
        login(request, user)
        messages.success(request, f"Welcome to WriteSphere, {name}!")
        return redirect('index')

    return render(request, 'register.html')

def user_login(request):
    if request.user.is_authenticated:
        return redirect('index')
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('index')
        else:
            messages.error(request, "Invalid email or password.")
    return render(request, 'login.html')

def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('index')

def fpass(request):
    if request.method == "POST": 
       try:
            user = User.objects.get(email=request.POST['email'])
            otp = random.randint(1001,9999)
            subject='OTP for Forgot-Password'
            name = user.first_name if hasattr(user, 'first_name') and user.first_name else user.username
            message='Hi '+ name + ', your otp is : '+str(otp)
            email_from = getattr(settings, 'EMAIL_HOST_USER', 'noreply@writesphere.com')
            recipient_list=[user.email,]
            send_mail(subject,message,email_from,recipient_list)
            #session generate for otp 
            request.session['email']=user.email
            request.session['otp']=otp
            return redirect('otp')
       
       except User.DoesNotExist:
            msg = "Email does not exist!!"
            return render(request,'fpass.html',{'msg':msg})
       except Exception as e:
            msg = f"Error sending email: {str(e)}"
            print(f"Error: {e}")
            return render(request,'fpass.html',{'msg':msg})
    else:     
        return render(request,'fpass.html')
    
def otp(request):
    if request.method=="POST":
       try:
           
          otp = int(request.session.get('otp', 0))
          uotp= int(request.POST['uotp'])

      
          if otp == uotp:
               del request.session['otp']
               return redirect('npass')
            
          else:
                msg =" Invalid OTP !!"
                return render(request,'otp.html',{'msg':msg})
       
       except: 
            pass

    else:   
        return render(request,'otp.html')
    
def npass(request):
    if request.method=="POST":
        try :
            user=User.objects.get(email = request.session['email'])
            if request.POST['npassword']==request.POST['cnpassword']:
                user.set_password(request.POST['npassword'])
                user.save()
                del request.session['email']
                messages.success(request, "Password reset successfully. You can now login.")
                return redirect('login')
            else:
                msg =" New password & Confirm new password does not match !!"
                return render(request,'npass.html',{'msg':msg})

        except:
             pass    
    else:
        return render(request,'npass.html')