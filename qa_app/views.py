from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .forms import CustomUserCreationForm

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user) # Log the user in directly after registration
            messages.success(request, 'Registration successful! You are now logged in.')
            return redirect('/') # Redirect to home page or a dashboard
        else:
            # It's good practice to pass the form with errors back to the template
            messages.error(request, 'Registration failed. Please correct the errors below.')
            return render(request, 'qa_app/register.html', {'form': form})
    else:
        form = CustomUserCreationForm()
    return render(request, 'qa_app/register.html', {'form': form})

# A simple home page view to redirect to after login/registration for now
def home(request):
    return render(request, 'qa_app/home.html')

# Q&A Views
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Question, Answer
from .forms import QuestionForm, AnswerForm

class QuestionListView(ListView):
    model = Question
    template_name = 'qa_app/question_list.html'
    context_object_name = 'questions'
    ordering = ['-created_at'] # Show newest questions first
    paginate_by = 10 # Optional: add pagination

@login_required
def ask_question(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.author = request.user
            question.save()
            messages.success(request, 'Your question has been posted!')
            return redirect(reverse('question_detail', kwargs={'pk': question.pk}))
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = QuestionForm()
    return render(request, 'qa_app/ask_question.html', {'form': form})

def question_detail(request, pk):
    question = get_object_or_404(Question, pk=pk)
    answers = question.answers.all().order_by('created_at') # Oldest answers first, or by votes later
    
    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in to post an answer.")
            return redirect(reverse('login') + '?next=' + request.path) # Redirect to login

        answer_form = AnswerForm(request.POST)
        if answer_form.is_valid():
            answer = answer_form.save(commit=False)
            answer.question = question
            answer.author = request.user
            answer.save()
            messages.success(request, 'Your answer has been posted!')
            return redirect(reverse('question_detail', kwargs={'pk': question.pk}))
        else:
            # If form is invalid, re-render the page with the form and errors
            messages.error(request, 'There was an error with your answer. Please check the form.')
            context = {
                'question': question,
                'answers': answers,
                'answer_form': answer_form # Pass the invalid form back
            }
            return render(request, 'qa_app/question_detail.html', context)
    else:
        answer_form = AnswerForm() # Empty form for GET request

    context = {
        'question': question,
        'answers': answers,
        'answer_form': answer_form
    }
    return render(request, 'qa_app/question_detail.html', context)

# Voting Views
from .models import Vote
from django.http import HttpResponseForbidden, HttpResponseRedirect

@login_required
def vote_question(request, question_id, vote_type_str):
    question = get_object_or_404(Question, pk=question_id)
    vote_type = Vote.UPVOTE if vote_type_str == 'upvote' else Vote.DOWNVOTE

    if question.author == request.user:
        messages.error(request, "You cannot vote on your own question.")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('question_detail', args=[question_id])))

    try:
        vote = Vote.objects.get(user=request.user, question=question)
        if vote.vote_type == vote_type: # User clicked the same button again (e.g., upvoted twice)
            vote.delete()
            messages.success(request, "Your vote has been removed.")
        else: # User changed their vote (e.g., from downvote to upvote)
            vote.vote_type = vote_type
            vote.save()
            messages.success(request, "Your vote has been changed.")
    except Vote.DoesNotExist: # New vote
        Vote.objects.create(user=request.user, question=question, vote_type=vote_type)
        messages.success(request, "Your vote has been recorded.")
    
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('question_detail', args=[question_id])))


@login_required
def vote_answer(request, answer_id, vote_type_str):
    answer = get_object_or_404(Answer, pk=answer_id)
    vote_type = Vote.UPVOTE if vote_type_str == 'upvote' else Vote.DOWNVOTE

    if answer.author == request.user:
        messages.error(request, "You cannot vote on your own answer.")
        return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('question_detail', args=[answer.question.id])))

    try:
        vote = Vote.objects.get(user=request.user, answer=answer)
        if vote.vote_type == vote_type: # Clicked same button
            vote.delete()
            messages.success(request, "Your vote has been removed.")
        else: # Changed vote
            vote.vote_type = vote_type
            vote.save()
            messages.success(request, "Your vote has been changed.")
    except Vote.DoesNotExist: # New vote
        Vote.objects.create(user=request.user, answer=answer, vote_type=vote_type)
        messages.success(request, "Your vote has been recorded.")
        
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('question_detail', args=[answer.question.id])))
