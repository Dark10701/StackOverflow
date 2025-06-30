from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Question(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='questions')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    def get_vote_score(self):
        # Calculate net score: upvotes - downvotes
        upvotes = self.votes.filter(vote_type=Vote.UPVOTE).count()
        downvotes = self.votes.filter(vote_type=Vote.DOWNVOTE).count()
        return upvotes - downvotes

class Answer(models.Model):
    content = models.TextField()
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='answers')
    created_at = models.DateTimeField(default=timezone.now)
    # is_accepted = models.BooleanField(default=False) # Optional: for marking the best answer

    def __str__(self):
        return f"Answer to '{self.question.title[:30]}...' by {self.author.username}"

    def get_vote_score(self):
        # Calculate net score: upvotes - downvotes
        upvotes = self.votes.filter(vote_type=Vote.UPVOTE).count()
        downvotes = self.votes.filter(vote_type=Vote.DOWNVOTE).count()
        return upvotes - downvotes


# Vote Model
class Vote(models.Model):
    UPVOTE = 1
    DOWNVOTE = -1
    VOTE_CHOICES = (
        (UPVOTE, 'Upvote'),
        (DOWNVOTE, 'Downvote'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_votes')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='votes', null=True, blank=True)
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE, related_name='votes', null=True, blank=True)
    vote_type = models.IntegerField(choices=VOTE_CHOICES)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # Ensure a user can only vote once per question or answer
        # A user can vote on a question OR an answer, not both in the same Vote record.
        # This unique_together might need refinement based on how we structure things.
        # If a vote is exclusively for a question OR an answer, we might need a constraint to ensure
        # only one of (question, answer) is set. For now, this constraint covers one vote per item.
        unique_together = (('user', 'question'), ('user', 'answer'))
        # A better constraint might be a custom clean method or specific database constraints
        # if we need to strictly enforce that only one of question/answer can be non-null.
        # For now, the application logic will handle ensuring a vote is for one or the other.

    def __str__(self):
        item_type = "Question" if self.question else "Answer"
        item_id = self.question.id if self.question else self.answer.id
        vote_action = "Upvoted" if self.vote_type == self.UPVOTE else "Downvoted"
        return f"{self.user.username} {vote_action} {item_type} {item_id}"
