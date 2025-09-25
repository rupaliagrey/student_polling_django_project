from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Question, Choice, Vote

def index(request):
    """Public index showing latest polls (voting requires login)."""
    questions = Question.objects.order_by('-pub_date')
    return render(request, 'ru/index.html', {'questions': questions})


def register(request):
    """Register new user (any email allowed)."""
    from .forms import StudentRegisterForm
    if request.method == 'POST':
        form = StudentRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful. Please log in.')
            return redirect('ru:login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentRegisterForm()
    return render(request, 'ru/register.html', {'form': form})


def user_login(request):
    """Login page using Django AuthenticationForm."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('ru:index')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    return render(request, 'ru/login.html', {'form': form})


@login_required(login_url='ru:login')
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('ru:login')


@login_required(login_url='ru:login')
def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    already_voted = Vote.objects.filter(user=request.user, question=question).exists()
    return render(request, 'ru/detail.html', {
        'question': question,
        'already_voted': already_voted  # 👈 send flag to template
    })


@login_required(login_url='ru:login')
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    # 🚫 Prevent double voting
    if Vote.objects.filter(user=request.user, question=question).exists():
        messages.warning(request, "You have already voted on this poll.")
        return redirect('ru:results', question_id=question.id)

    if request.method == 'POST':
        choice_id = request.POST.get('choice')
        try:
            selected_choice = question.choices.get(pk=choice_id)
        except (Choice.DoesNotExist, TypeError, ValueError):
            messages.error(request, "Please select a valid choice.")
            return redirect('ru:detail', question_id=question.id)

        # Record the vote
        selected_choice.votes += 1
        selected_choice.save()
        Vote.objects.create(user=request.user, question=question)

        messages.success(request, "✅ Thanks — your vote has been recorded.")
        return redirect('ru:results', question_id=question.id)

    return redirect('ru:detail', question_id=question.id)


@login_required(login_url='ru:login')
def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'ru/results.html', {'question': question})


def password_reset_request(request):
    if request.method == "POST":
        form = PasswordResetForm(request.POST)
        if form.is_valid():
            form.save(
                request=request,
                use_https=request.is_secure(),
                email_template_name='registration/password_reset_email.html',
            )
            messages.success(request, "If that email is registered, an email has been sent with reset instructions.")
            return redirect('ru:login')
    else:
        form = PasswordResetForm()
    return render(request, 'registration/password_reset_form.html', {'form': form})
