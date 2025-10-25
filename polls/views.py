from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib import messages
from django.urls import reverse, reverse_lazy
from django.views import generic
from django.views.generic import UpdateView, CreateView, DeleteView
from django.contrib.auth.views import LoginView, PasswordChangeView
from .models import Question, Choice, Vote, AdvUser
from .forms import ChangeUserInfoForm, QuestionForm, RegisterUserForm
from django.utils import timezone




class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        return Question.objects.filter(expires_at__gt=timezone.now()).order_by('-pub_date')


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    if not question.is_active():
        messages.error(request, "Опрос завершён. Вы не можете голосовать.")
        return redirect('polls:results', pk=question.id)

    if Vote.objects.filter(user=request.user, question=question).exists():
        messages.info(request, "Вы уже голосовали в этом опросе.")
        return redirect('polls:results', pk=question.id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': 'Вы не сделали выбор.',
        })
    else:
        Vote.objects.create(user=request.user, question=question, choice=selected_choice)
        return redirect('polls:results', pk=question.id)

class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['already_voted'] = Vote.objects.filter(user=self.request.user, question=self.object).exists()
        return context


class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        question = self.object

        total_votes = question.vote_set.count()
        choices_with_percent = []
        for choice in question.choice_set.all():
            vote_count = choice.vote_set.count()
            percent = round(vote_count / total_votes * 100, 1) if total_votes > 0 else 0
            choices_with_percent.append({
                'choice': choice,
                'percent': percent,
                'votes': vote_count,
            })

        context['choices_with_percent'] = choices_with_percent
        context['total_votes'] = total_votes
        return context


class BBLoginView(LoginView):
    template_name = 'polls/login.html'


@login_required
def profile(request):
    return render(request, 'polls/profile.html')


def logout_view(request):
    logout(request)
    return redirect('polls:index')


class ChangeUserInfoView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = AdvUser
    template_name = 'polls/change_user_info.html'
    form_class = ChangeUserInfoForm
    success_url = reverse_lazy('polls:profile')
    success_message = "Данные профиля обновлены."

    def get_object(self):
        return self.request.user


class BBPasswordChangeView(LoginRequiredMixin, SuccessMessageMixin, PasswordChangeView):
    template_name = 'polls/password_change.html'
    success_url = reverse_lazy('polls:profile')
    success_message = "Пароль изменён."


class RegisterUserView(CreateView):
    model = AdvUser
    template_name = 'polls/register_user.html'
    form_class = RegisterUserForm
    success_url = reverse_lazy('polls:login')


class DeleteUserView(LoginRequiredMixin, DeleteView):
    model = AdvUser
    template_name = 'polls/delete_user.html'
    success_url = reverse_lazy('polls:index')

    def get_object(self):
        return self.request.user

    def post(self, request, *args, **kwargs):
        logout(request)
        messages.success(request, "Ваш профиль удалён.")
        return super().post(request, *args, **kwargs)


@login_required
def question_add(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES)
        if form.is_valid():
            question = form.save(commit=False)
            question.author = request.user
            question.save()

            # Создаём 2 варианта по умолчанию (минимум должен быть)
            choice_texts = request.POST.getlist('choice_texts')
            for text in choice_texts:
                if text.strip():
                    Choice.objects.create(question=question, choice_text=text.strip())

            messages.success(request, "Вопрос добавлен.")
            return redirect('polls:index')
    else:
        form = QuestionForm()

    return render(request, 'polls/question_add.html', {'form': form})