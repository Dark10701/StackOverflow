from django.urls import path
from django.contrib.auth import views as auth_views
from . import views # Import views from the current app

# URLs for authentication (login, logout, register) are kept separate for clarity
# and are typically included under something like /accounts/ in the project's main urls.py

# URLs for Q&A features
qa_urlpatterns = [
    path('', views.QuestionListView.as_view(), name='question_list'), # List all questions
    path('ask/', views.ask_question, name='ask_question'),
    path('question/<int:pk>/', views.question_detail, name='question_detail'),
    # Voting URLs
    path('question/<int:question_id>/vote/<str:vote_type_str>/', views.vote_question, name='vote_question'),
    path('answer/<int:answer_id>/vote/<str:vote_type_str>/', views.vote_answer, name='vote_answer'),
]

# Existing authentication URLs
auth_urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='qa_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
    path('register/', views.register, name='register'),
]

urlpatterns = auth_urlpatterns # Initially, just the auth ones for /accounts/ include

# We will have a separate include in the main urls.py for qa_urlpatterns, e.g., under /questions/
# Or, if you want qa_app to handle its own namespacing for both, you can combine them here and
# adjust the main urls.py include. For now, keeping them separate for clarity in what they do.
# The main project urls.py will include auth_urlpatterns via "accounts/" and qa_urlpatterns via "questions/" (or similar).

# The main urlpatterns variable should be defined for Django's include to work directly with qa_app.urls
# For the Q&A specific part, we'll import qa_urlpatterns directly in the project's urls.py

