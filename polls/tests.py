from django.test import TestCase
"""
Django Polls Application - Tam Test Suite
Tutorial Part 4 üçün bütün testlər
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
from .models import Question, Choice
import datetime


class QuestionModelTests(TestCase):
    """Question modeli üçün testlər"""
    
    def test_question_creation(self):
        """Question düzgün yaranır"""
        q = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        self.assertEqual(q.question_text, "Test sualı?")
        self.assertIsNotNone(q.pub_date)
    
    def test_question_str_method(self):
        """Question __str__ metodu düzgün işləyir"""
        q = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        self.assertEqual(str(q), "Test sualı?")
    
    # BURAYA ƏLAVƏ ET (yuxarıdakı testlərdən sonra):
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is older than 1 day.
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() returns True for questions whose pub_date
        is within the last day.
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)


class ChoiceModelTests(TestCase):
    """Choice modeli üçün testlər"""
    
    def setUp(self):
        self.question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
    
    def test_choice_creation(self):
        """Choice düzgün yaranır"""
        choice = Choice.objects.create(
            question=self.question,
            choice_text="Cavab 1",
            votes=0
        )
        self.assertEqual(choice.choice_text, "Cavab 1")
        self.assertEqual(choice.votes, 0)
        self.assertEqual(choice.question, self.question)
    
    def test_choice_default_votes(self):
        """Choice default olaraq 0 vote ilə yaranır"""
        choice = Choice.objects.create(
            question=self.question,
            choice_text="Cavab 1"
        )
        self.assertEqual(choice.votes, 0)


class IndexViewTests(TestCase):
    """IndexView üçün testlər"""
    
    def test_no_questions(self):
        """Heç bir sual yoxdursa, müvafiq mesaj göstərilir"""
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context['latest_question_list'], [])
    
    def test_past_question(self):
        """Keçmiş tarixli suallar index səhifəsində göstərilir"""
        question = Question.objects.create(
            question_text="Keçmiş sual?",
            pub_date=timezone.now() - datetime.timedelta(days=30)
        )
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [question]
        )
    
    def test_future_question(self):
        """Gələcək tarixli suallar index səhifəsində göstərilməməlidir"""
        Question.objects.create(
            question_text="Gələcək sual?",
            pub_date=timezone.now() + datetime.timedelta(days=30)
        )
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(response.context['latest_question_list'], [])
    
    def test_multiple_questions(self):
        """Birdən çox sual düzgün sıralanır"""
        q1 = Question.objects.create(
            question_text="Sual 1?",
            pub_date=timezone.now() - datetime.timedelta(days=30)
        )
        q2 = Question.objects.create(
            question_text="Sual 2?",
            pub_date=timezone.now() - datetime.timedelta(days=5)
        )
        response = self.client.get(reverse('polls:index'))
        self.assertQuerySetEqual(
            response.context['latest_question_list'],
            [q2, q1]
        )


class DetailViewTests(TestCase):
    """DetailView üçün testlər"""
    
    def test_detail_view_with_valid_question(self):
        """Mövcud sual üçün detail view düzgün işləyir"""
        question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        url = reverse('polls:detail', args=(question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, question.question_text)
    
    def test_detail_view_with_invalid_question(self):
        """Mövcud olmayan sual üçün 404 qaytarır"""
        url = reverse('polls:detail', args=(999,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)
    
    def test_detail_view_displays_choices(self):
        """Detail view bütün cavabları göstərir"""
        question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        choice1 = Choice.objects.create(
            question=question,
            choice_text="Cavab 1",
            votes=0
        )
        choice2 = Choice.objects.create(
            question=question,
            choice_text="Cavab 2",
            votes=0
        )
        url = reverse('polls:detail', args=(question.id,))
        response = self.client.get(url)
        self.assertContains(response, choice1.choice_text)
        self.assertContains(response, choice2.choice_text)


class ResultsViewTests(TestCase):
    """ResultsView üçün testlər"""
    
    def test_results_view_with_valid_question(self):
        """Mövcud sual üçün results view düzgün işləyir"""
        question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        url = reverse('polls:results', args=(question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, question.question_text)
    
    def test_results_view_displays_votes(self):
        """Results view vote sayını göstərir"""
        question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        choice = Choice.objects.create(
            question=question,
            choice_text="Cavab 1",
            votes=5
        )
        url = reverse('polls:results', args=(question.id,))
        response = self.client.get(url)
        self.assertContains(response, "5 vote")


class VoteViewTests(TestCase):
    """vote() funksiyası üçün testlər"""
    
    def setUp(self):
        self.question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        self.choice1 = Choice.objects.create(
            question=self.question,
            choice_text="Cavab 1",
            votes=0
        )
        self.choice2 = Choice.objects.create(
            question=self.question,
            choice_text="Cavab 2",
            votes=0
        )
    
    def test_vote_with_valid_choice(self):
        """Düzgün cavab seçildikdə vote artır"""
        url = reverse('polls:vote', args=(self.question.id,))
        response = self.client.post(url, {'choice': self.choice1.id})
        
        # Results səhifəsinə redirect olunur
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            reverse('polls:results', args=(self.question.id,))
        )
        
        # Vote artıb
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice1.votes, 1)
    
    def test_vote_without_choice(self):
        """Cavab seçilmədikdə error mesajı göstərilir"""
        url = reverse('polls:vote', args=(self.question.id,))
        response = self.client.post(url, {})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You didn&#x27;t select a choice.")
        
        # Vote dəyişməyib
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice1.votes, 0)
    
    def test_vote_with_invalid_choice(self):
        """Mövcud olmayan cavab seçildikdə error qaytarır"""
        url = reverse('polls:vote', args=(self.question.id,))
        response = self.client.post(url, {'choice': 999})
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You didn&#x27;t select a choice.")
    
    def test_multiple_votes_increment_correctly(self):
        """Birdən çox vote düzgün artır"""
        url = reverse('polls:vote', args=(self.question.id,))
        
        # 3 dəfə vote
        self.client.post(url, {'choice': self.choice1.id})
        self.client.post(url, {'choice': self.choice1.id})
        self.client.post(url, {'choice': self.choice1.id})
        
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice1.votes, 3)
    
    def test_vote_uses_post_method_only(self):
        """vote() yalnız POST metodunu qəbul edir"""
        url = reverse('polls:vote', args=(self.question.id,))
        response = self.client.get(url, {'choice': self.choice1.id})
        
        # GET istəyi vote artırmamalıdır
        self.choice1.refresh_from_db()
        self.assertEqual(self.choice1.votes, 0)
    
    def test_vote_with_nonexistent_question(self):
        """Mövcud olmayan sual üçün 404 qaytarır"""
        url = reverse('polls:vote', args=(999,))
        response = self.client.post(url, {'choice': self.choice1.id})
        self.assertEqual(response.status_code, 404)


class URLTests(TestCase):
    """URL routing testləri"""
    
    def setUp(self):
        self.question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
    
    def test_index_url_resolves(self):
        """Index URL düzgün işləyir"""
        url = reverse('polls:index')
        self.assertEqual(url, '/polls/')
    
    def test_detail_url_resolves(self):
        """Detail URL düzgün işləyir"""
        url = reverse('polls:detail', args=(self.question.id,))
        self.assertEqual(url, f'/polls/{self.question.id}/')
    
    def test_results_url_resolves(self):
        """Results URL düzgün işləyir"""
        url = reverse('polls:results', args=(self.question.id,))
        self.assertEqual(url, f'/polls/{self.question.id}/results/')
    
    def test_vote_url_resolves(self):
        """Vote URL düzgün işləyir"""
        url = reverse('polls:vote', args=(self.question.id,))
        self.assertEqual(url, f'/polls/{self.question.id}/vote/')


class FormTests(TestCase):
    """Form və CSRF testləri"""
    
    def setUp(self):
        self.question = Question.objects.create(
            question_text="Test sualı?",
            pub_date=timezone.now()
        )
        self.choice = Choice.objects.create(
            question=self.question,
            choice_text="Cavab 1",
            votes=0
        )
    
    def test_detail_view_contains_form(self):
        """Detail view form elementini ehtiva edir"""
        url = reverse('polls:detail', args=(self.question.id,))
        response = self.client.get(url)
        self.assertContains(response, '<form')
        self.assertContains(response, 'type="radio"')
        self.assertContains(response, 'type="submit"')
    
    def test_csrf_token_in_form(self):
        """Form CSRF token ehtiva edir"""
        url = reverse('polls:detail', args=(self.question.id,))
        response = self.client.get(url)
        self.assertContains(response, 'csrfmiddlewaretoken')


class IntegrationTests(TestCase):
    """End-to-end integration testləri"""
    
    def test_complete_voting_flow(self):
        """Tam voting flow-u işləyir: index -> detail -> vote -> results"""
        # Question yarat
        question = Question.objects.create(
            question_text="İntegrasiya testi?",
            pub_date=timezone.now()
        )
        choice = Choice.objects.create(
            question=question,
            choice_text="Bəli",
            votes=0
        )
        
        # Index səhifəsi
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, question.question_text)
        
        # Detail səhifəsi
        response = self.client.get(reverse('polls:detail', args=(question.id,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, choice.choice_text)
        
        # Vote
        response = self.client.post(
            reverse('polls:vote', args=(question.id,)),
            {'choice': choice.id}
        )
        self.assertEqual(response.status_code, 302)
        
        # Results səhifəsi
        response = self.client.get(reverse('polls:results', args=(question.id,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "1 vote")