from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Question, Answer, Vote # Import Vote model
from django.utils import timezone
from django.db import IntegrityError # For testing unique constraints
from django.contrib.messages import get_messages # To check messages after redirect
import sys # For printing form errors in test

class QAModelTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username='user1', password='password123', email='user1@example.com')
        self.user2 = User.objects.create_user(username='user2', password='password123', email='user2@example.com')
        self.question1 = Question.objects.create(
            title='Test Question Title 1',
            content='Content for question 1.',
            author=self.user1
        )
        self.answer1 = Answer.objects.create(
            content='Test Answer 1 for Question 1',
            question=self.question1,
            author=self.user2
        )

    def test_question_creation(self):
        self.assertEqual(self.question1.title, 'Test Question Title 1')
        self.assertEqual(self.question1.author.username, 'user1')
        self.assertTrue(self.question1.created_at <= timezone.now())
        self.assertEqual(str(self.question1), 'Test Question Title 1')

    def test_answer_creation(self):
        self.assertEqual(self.answer1.content, 'Test Answer 1 for Question 1')
        self.assertEqual(self.answer1.question, self.question1)
        self.assertEqual(self.answer1.author.username, 'user2')
        self.assertEqual(str(self.answer1), f"Answer to '{self.question1.title[:30]}...' by {self.user2.username}")
        self.assertEqual(self.question1.answers.count(), 1)

    def test_vote_creation_question(self):
        vote = Vote.objects.create(user=self.user2, question=self.question1, vote_type=Vote.UPVOTE)
        self.assertEqual(vote.user, self.user2)
        self.assertEqual(vote.question, self.question1)
        self.assertEqual(vote.vote_type, Vote.UPVOTE)
        self.assertIsNone(vote.answer)
        self.assertEqual(str(vote), f"{self.user2.username} Upvoted Question {self.question1.id}")

    def test_vote_creation_answer(self):
        vote = Vote.objects.create(user=self.user1, answer=self.answer1, vote_type=Vote.DOWNVOTE)
        self.assertEqual(vote.user, self.user1)
        self.assertEqual(vote.answer, self.answer1)
        self.assertEqual(vote.vote_type, Vote.DOWNVOTE)
        self.assertIsNone(vote.question)
        self.assertEqual(str(vote), f"{self.user1.username} Downvoted Answer {self.answer1.id}")

    def test_get_vote_score_question(self):
        Vote.objects.create(user=self.user2, question=self.question1, vote_type=Vote.UPVOTE)
        Vote.objects.create(user=User.objects.create_user('user3'), question=self.question1, vote_type=Vote.UPVOTE)
        Vote.objects.create(user=User.objects.create_user('user4'), question=self.question1, vote_type=Vote.DOWNVOTE)
        self.assertEqual(self.question1.get_vote_score(), 1) # 2 up, 1 down

    def test_get_vote_score_answer(self):
        Vote.objects.create(user=self.user1, answer=self.answer1, vote_type=Vote.UPVOTE)
        Vote.objects.create(user=User.objects.create_user('user3_ans'), answer=self.answer1, vote_type=Vote.DOWNVOTE)
        Vote.objects.create(user=User.objects.create_user('user4_ans'), answer=self.answer1, vote_type=Vote.DOWNVOTE)
        self.assertEqual(self.answer1.get_vote_score(), -1) # 1 up, 2 down
        
    def test_vote_uniqueness_question(self):
        # User2 upvotes question1
        Vote.objects.create(user=self.user2, question=self.question1, vote_type=Vote.UPVOTE)
        # User2 cannot upvote question1 again
        with self.assertRaises(IntegrityError):
            Vote.objects.create(user=self.user2, question=self.question1, vote_type=Vote.UPVOTE)

    def test_vote_uniqueness_answer(self):
        # User1 downvotes answer1
        Vote.objects.create(user=self.user1, answer=self.answer1, vote_type=Vote.DOWNVOTE)
        # User1 cannot downvote answer1 again
        with self.assertRaises(IntegrityError):
            Vote.objects.create(user=self.user1, answer=self.answer1, vote_type=Vote.DOWNVOTE)


class QAViewTests(TestCase):

    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='viewtestuser1', password='password123', email='vtuser1@example.com')
        self.user2 = User.objects.create_user(username='viewtestuser2', password='password123', email='vtuser2@example.com')
        
        self.question1 = Question.objects.create(title='View Test Question 1', content='Content 1', author=self.user1)
        self.answer1 = Answer.objects.create(question=self.question1, content='View Test Answer 1', author=self.user2)

    # ... [previous view tests remain unchanged] ...
    def test_home_page_view(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/home.html')

    def test_login_page_view(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/login.html')

    def test_register_page_view(self):
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/register.html')

    def test_question_list_view(self):
        response = self.client.get(reverse('question_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/question_list.html')
        self.assertContains(response, self.question1.title)

    def test_question_detail_view(self):
        response = self.client.get(reverse('question_detail', kwargs={'pk': self.question1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/question_detail.html')
        self.assertContains(response, self.question1.title)
        self.assertContains(response, self.question1.content)

    def test_ask_question_view_get_not_logged_in(self):
        response = self.client.get(reverse('ask_question'))
        self.assertEqual(response.status_code, 302) 
        self.assertIn(reverse('login'), response.url)

    def test_ask_question_view_get_logged_in(self):
        self.client.login(username='viewtestuser1', password='password123')
        response = self.client.get(reverse('ask_question'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'qa_app/ask_question.html')

    def test_post_answer_not_logged_in(self):
        response = self.client.post(reverse('question_detail', kwargs={'pk': self.question1.pk}), {'content': 'Test answer'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_ask_question_view_post_logged_in(self):
        self.client.login(username='viewtestuser1', password='password123')
        initial_question_count = Question.objects.count()
        response = self.client.post(reverse('ask_question'), {'title': 'New Q via Test', 'content': 'Details'})
        self.assertEqual(response.status_code, 302) 
        self.assertEqual(Question.objects.count(), initial_question_count + 1)
        new_question = Question.objects.latest('created_at')
        self.assertEqual(new_question.title, 'New Q via Test')
        self.assertIn(reverse('question_detail', kwargs={'pk': new_question.pk}), response.url)

    def test_user_registration(self):
        initial_user_count = User.objects.count() 
        registration_data = {
            'username': 'newreguser', 'email': 'newreg@example.com', 
            'password1': 'ValidPass123!', 'password2': 'ValidPass123!'
        }
        response = self.client.post(reverse('register'), registration_data)
        if response.status_code == 200 and response.context and 'form' in response.context:
            form = response.context['form']
            if form.errors:
                sys.stderr.write(f"\n[DEBUG] Reg form errors: {form.errors.as_json(escape_html=True)}\n")
                self.fail(f"Reg failed. Errors: {form.errors.as_json(escape_html=True)}")
        self.assertEqual(response.status_code, 302, f"Reg POST redirect failed. Status: {response.status_code}")
        self.assertEqual(User.objects.count(), initial_user_count + 1)
        self.assertTrue(User.objects.filter(username='newreguser').exists())
        self.assertEqual(response.url, reverse('home'))
        response_redirected = self.client.get(response.url) 
        self.assertContains(response_redirected, "Registration successful!")

    def test_post_answer_logged_in(self):
        self.client.login(username='viewtestuser1', password='password123')
        initial_answer_count = self.question1.answers.count()
        response = self.client.post(reverse('question_detail', kwargs={'pk': self.question1.pk}), {'content': 'A new answer'}) 
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.question1.answers.count(), initial_answer_count + 1)
        expected_redirect_url = reverse('question_detail', kwargs={'pk': self.question1.pk})
        self.assertEqual(response.url, expected_redirect_url)
        response_redirected = self.client.get(response.url)
        self.assertContains(response_redirected, "Your answer has been posted!")
        self.assertContains(response_redirected, 'A new answer')


    # --- Voting View Tests ---
    def test_vote_question_requires_login(self):
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote']))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(reverse('login') in response.url)

    def test_vote_answer_requires_login(self):
        response = self.client.get(reverse('vote_answer', args=[self.answer1.id, 'upvote']))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(reverse('login') in response.url)

    def test_vote_own_question_forbidden(self):
        self.client.login(username='viewtestuser1', password='password123') # user1 is author of question1
        # Pass HTTP_REFERER to simulate coming from a page, so redirect can use it
        referer_url = reverse('question_detail', args=[self.question1.id])
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote']), HTTP_REFERER=referer_url, follow=True)
        self.assertEqual(response.status_code, 200) # After following redirect
        messages = list(get_messages(response.wsgi_request)) # Use get_messages
        self.assertTrue(any("You cannot vote on your own question." in str(m) for m in messages))
        self.assertEqual(self.question1.get_vote_score(), 0)

    def test_vote_own_answer_forbidden(self):
        self.client.login(username='viewtestuser2', password='password123') # user2 is author of answer1
        referer_url = reverse('question_detail', args=[self.question1.id])
        response = self.client.get(reverse('vote_answer', args=[self.answer1.id, 'upvote']), HTTP_REFERER=referer_url, follow=True)
        self.assertEqual(response.status_code, 200) # After following redirect
        messages = list(get_messages(response.wsgi_request)) # Use get_messages
        self.assertTrue(any("You cannot vote on your own answer." in str(m) for m in messages))
        self.assertEqual(self.answer1.get_vote_score(), 0)

    def test_upvote_question_new_vote(self):
        self.client.login(username='viewtestuser2', password='password123') # user2 is not author
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote']), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.question1.get_vote_score(), 1)
        self.assertTrue(Vote.objects.filter(user=self.user2, question=self.question1, vote_type=Vote.UPVOTE).exists())
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Your vote has been recorded." in str(m) for m in messages))


    def test_downvote_question_new_vote(self):
        self.client.login(username='viewtestuser2', password='password123')
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'downvote']), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.question1.get_vote_score(), -1)
        self.assertTrue(Vote.objects.filter(user=self.user2, question=self.question1, vote_type=Vote.DOWNVOTE).exists())

    def test_toggle_upvote_question(self): # Click upvote twice
        self.client.login(username='viewtestuser2', password='password123')
        self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote'])) # First upvote
        self.assertEqual(self.question1.get_vote_score(), 1)
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote']), follow=True) 
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.question1.get_vote_score(), 0) # Vote removed
        self.assertFalse(Vote.objects.filter(user=self.user2, question=self.question1).exists())
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Your vote has been removed." in str(m) for m in messages))


    def test_change_vote_question_from_up_to_down(self):
        self.client.login(username='viewtestuser2', password='password123')
        self.client.get(reverse('vote_question', args=[self.question1.id, 'upvote'])) 
        self.assertEqual(self.question1.get_vote_score(), 1)
        response = self.client.get(reverse('vote_question', args=[self.question1.id, 'downvote']), follow=True) 
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.question1.get_vote_score(), -1)
        self.assertTrue(Vote.objects.filter(user=self.user2, question=self.question1, vote_type=Vote.DOWNVOTE).exists())
        messages = list(get_messages(response.wsgi_request))
        self.assertTrue(any("Your vote has been changed." in str(m) for m in messages))

    def test_upvote_answer_new_vote(self):
        self.client.login(username='viewtestuser1', password='password123') 
        response = self.client.get(reverse('vote_answer', args=[self.answer1.id, 'upvote']), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.answer1.get_vote_score(), 1)
        self.assertTrue(Vote.objects.filter(user=self.user1, answer=self.answer1, vote_type=Vote.UPVOTE).exists())

    def test_toggle_downvote_answer(self):
        self.client.login(username='viewtestuser1', password='password123')
        self.client.get(reverse('vote_answer', args=[self.answer1.id, 'downvote'])) 
        self.assertEqual(self.answer1.get_vote_score(), -1)
        response = self.client.get(reverse('vote_answer', args=[self.answer1.id, 'downvote']), follow=True) 
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.answer1.get_vote_score(), 0)
        self.assertFalse(Vote.objects.filter(user=self.user1, answer=self.answer1).exists())

    def test_change_vote_answer_from_down_to_up(self):
        self.client.login(username='viewtestuser1', password='password123')
        self.client.get(reverse('vote_answer', args=[self.answer1.id, 'downvote'])) 
        self.assertEqual(self.answer1.get_vote_score(), -1)
        response = self.client.get(reverse('vote_answer', args=[self.answer1.id, 'upvote']), follow=True) 
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.answer1.get_vote_score(), 1)
        self.assertTrue(Vote.objects.filter(user=self.user1, answer=self.answer1, vote_type=Vote.UPVOTE).exists())

